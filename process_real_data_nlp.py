"""
Script untuk memproses real_data_tweet_2025_fixed.xlsx dengan NLP
dan menghasilkan output dalam format yang diinginkan.
"""

import os
import shutil
from datetime import datetime
from pathlib import Path

import pandas as pd

# Import NLP functions dari services/csv_data.py
from services.csv_data import (
    process_tweet_with_nlp,
    clean_text,
    normalize_informal_text,
    _find_matches,
    KAMUS_OBAT,
    KAMUS_GEJALA,
    OBAT_TARGET_ALLOWED,
    CSV_FILE_PATH,
    ALL_COLUMNS
)

# File paths
INPUT_FILE = "real_data_tweet_2025_fixed.xlsx"
OUTPUT_EXCEL = "nlp_labeled_output.xlsx"
OUTPUT_SUMMARY = "nlp_classification_summary.txt"


def normalize_obat_name(obat_str: str) -> str:
    """Normalisasi nama obat ke format standar."""
    if pd.isna(obat_str) or not obat_str or str(obat_str).strip() == "":
        return None
    
    obat_lower = str(obat_str).lower().strip()
    
    # Cek mapping langsung
    if obat_lower in OBAT_TARGET_ALLOWED:
        return OBAT_TARGET_ALLOWED[obat_lower]
    
    # Cek kamus obat
    for obat in KAMUS_OBAT:
        if obat in obat_lower:
            # Normalize ke standar
            if obat in ["parasetamol", "paracetamol", "pct"]:
                return "Parasetamol"
            elif obat in ["ibuprofen", "proris"]:
                return "Ibuprofen"
            elif obat in ["ctm", "chlorpheniramine"]:
                return "CTM"
    
    # Jika "Both" atau tidak dikenali, coba detect dari text
    return None


def backup_current_data():
    """Backup current_data.csv jika ada."""
    if os.path.exists(CSV_FILE_PATH):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"{CSV_FILE_PATH}.backup_{timestamp}"
        shutil.copy2(CSV_FILE_PATH, backup_path)
        print(f"✓ Backup dibuat: {backup_path}")
        return True
    return False


def process_excel_with_nlp():
    """Proses file Excel dengan NLP pipeline."""
    print("=" * 80)
    print("PROSES NLP FARMACOVIGILANS")
    print("=" * 80)
    
    # 1. Backup current data
    print("\n[1/7] Backup data yang ada...")
    backup_current_data()
    
    # 2. Baca file Excel
    print(f"\n[2/7] Membaca file input: {INPUT_FILE}")
    df = pd.read_excel(INPUT_FILE)
    print(f"✓ Berhasil membaca {len(df)} baris data")
    print(f"  Kolom: {list(df.columns)}")
    
    # 3. Initialize output columns
    print("\n[3/7] Menyiapkan kolom output...")
    
    # Copy dataframe untuk output
    output_df = df.copy()
    
    # Tambahkan kolom output
    output_df['Tweet_Cleaned'] = ''
    output_df['NLP_Label'] = ''
    output_df['NLP_Confidence'] = 1.0  # Rule-based = 100% confidence
    output_df['Key_Words_Found'] = ''
    
    # Prepare data untuk dashboard CSV
    dashboard_data = []
    
    # 4. Proses setiap tweet dengan NLP
    print("\n[4/7] Memproses tweet dengan NLP...")
    processed_count = 0
    eso_count = 0
    non_eso_count = 0
    
    for idx, row in df.iterrows():
        tweet_text = str(row['Tweet_Asli'])
        obat_raw = row['Obat']
        tanggal = row['Tanggal']
        
        # Normalisasi obat
        obat_normalized = normalize_obat_name(obat_raw)
        
        # Jalankan NLP
        nlp_result = process_tweet_with_nlp(tweet_text, obat_normalized)
        
        # Update output dataframe
        output_df.at[idx, 'Tweet_Cleaned'] = nlp_result['tweet_text_cleaned']
        output_df.at[idx, 'NLP_Label'] = nlp_result['label_sistem']
        output_df.at[idx, 'Key_Words_Found'] = nlp_result['gejala_terdeteksi'] or ''
        
        # Update obat jika terdeteksi dari NLP
        if nlp_result['obat_target']:
            output_df.at[idx, 'Obat'] = nlp_result['obat_target']
        
        # Hitung statistik
        if nlp_result['label_sistem'] == 'ESO':
            eso_count += 1
        else:
            non_eso_count += 1
        
        processed_count += 1
        
        # Prepare untuk dashboard
        dashboard_row = {
            'tweet_id_original': str(row['No']),
            'tweet_text': tweet_text,
            'created_at': tanggal,
            'obat_target': nlp_result['obat_target'],
            'tweet_text_cleaned': nlp_result['tweet_text_cleaned'],
            'tweet_text_preprocessed': nlp_result['tweet_text_preprocessed'],
            'label_sistem': nlp_result['label_sistem'],
            'gejala_terdeteksi': nlp_result['gejala_terdeteksi'],
            'kata_kunci_temporal': nlp_result['kata_kunci_temporal'],
            'is_verified': True,
            'label_manual': None
        }
        dashboard_data.append(dashboard_row)
        
        if (idx + 1) % 50 == 0:
            print(f"  Progress: {idx + 1}/{len(df)} tweets diproses")
    
    print(f"✓ Selesai memproses {processed_count} tweets")
    print(f"  - ESO: {eso_count} ({(eso_count/processed_count*100):.1f}%)")
    print(f"  - Non-ESO: {non_eso_count} ({(non_eso_count/processed_count*100):.1f}%)")
    
    # 5. Simpan output Excel dengan format custom
    print(f"\n[5/7] Menyimpan output Excel: {OUTPUT_EXCEL}")
    
    # Pilih kolom untuk output sesuai format yang diinginkan
    output_columns = ['No', 'Tanggal', 'Tweet_Asli', 'Obat', 'Tweet_Cleaned', 'NLP_Label', 'NLP_Confidence', 'Key_Words_Found']
    output_df_final = output_df[output_columns]
    
    output_df_final.to_excel(OUTPUT_EXCEL, index=False)
    print(f"✓ Output Excel tersimpan: {OUTPUT_EXCEL}")
    
    # 6. Update dashboard CSV
    print(f"\n[6/7] Mengupdate dashboard CSV: {CSV_FILE_PATH}")
    
    dashboard_df = pd.DataFrame(dashboard_data)
    
    # Pastikan semua kolom ada
    for col in ALL_COLUMNS:
        if col not in dashboard_df.columns:
            dashboard_df[col] = None
    
    dashboard_df = dashboard_df[ALL_COLUMNS]
    
    # Simpan ke CSV
    os.makedirs(os.path.dirname(CSV_FILE_PATH), exist_ok=True)
    dashboard_df.to_csv(CSV_FILE_PATH, index=False)
    print(f"✓ Dashboard CSV diupdate: {CSV_FILE_PATH}")
    
    # 7. Generate laporan summary
    print(f"\n[7/7] Membuat laporan summary: {OUTPUT_SUMMARY}")
    generate_summary(dashboard_df, eso_count, non_eso_count, processed_count)
    
    print("\n" + "=" * 80)
    print("PROSES SELESAI!")
    print("=" * 80)
    print(f"\nOutput yang dihasilkan:")
    print(f"  1. {OUTPUT_EXCEL} - File Excel dengan format custom")
    print(f"  2. {CSV_FILE_PATH} - File CSV untuk dashboard")
    print(f"  3. {OUTPUT_SUMMARY} - Laporan summary klasifikasi")
    print(f"\nSilakan refresh dashboard untuk melihat data terbaru.")


def generate_summary(df: pd.DataFrame, eso_count: int, non_eso_count: int, total: int):
    """Generate laporan summary klasifikasi."""
    with open(OUTPUT_SUMMARY, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("LAPORAN KLASIFIKASI NLP FARMACOVIGILANS\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"Waktu Generate: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Source File: {INPUT_FILE}\n\n")
        
        f.write("=" * 80 + "\n")
        f.write("STATISTIK KLASIFIKASI\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"Total Tweet: {total}\n")
        f.write(f"ESO (Efek Samping Obat): {eso_count} ({(eso_count/total*100):.2f}%)\n")
        f.write(f"Non-ESO: {non_eso_count} ({(non_eso_count/total*100):.2f}%)\n\n")
        
        # Distribusi per obat
        f.write("=" * 80 + "\n")
        f.write("DISTRIBUSI PER OBAT\n")
        f.write("=" * 80 + "\n\n")
        
        obat_stats = df.groupby('obat_target').agg({
            'label_sistem': lambda x: (x == 'ESO').sum(),
            'tweet_id_original': 'count'
        }).rename(columns={'label_sistem': 'ESO', 'tweet_id_original': 'Total'})
        
        for obat, stats in obat_stats.iterrows():
            eso = int(stats['ESO'])
            tot = int(stats['Total'])
            non_eso = tot - eso
            persen = (eso / tot * 100) if tot > 0 else 0
            f.write(f"{obat}:\n")
            f.write(f"  Total: {tot}\n")
            f.write(f"  ESO: {eso} ({persen:.2f}%)\n")
            f.write(f"  Non-ESO: {non_eso}\n\n")
        
        # Gejala populer
        f.write("=" * 80 + "\n")
        f.write("10 GEJALA POPULER (ESO)\n")
        f.write("=" * 80 + "\n\n")
        
        eso_df = df[df['label_sistem'] == 'ESO']
        all_gejala = []
        
        for idx, row in eso_df.iterrows():
            gejala_str = row['gejala_terdeteksi']
            if pd.notna(gejala_str) and gejala_str.strip():
                for gejala in gejala_str.split(','):
                    gejala = gejala.strip()
                    if gejala:
                        all_gejala.append(gejala)
        
        if all_gejala:
            gejala_series = pd.Series(all_gejala)
            gejala_counts = gejala_series.value_counts().head(10)
            
            for idx, (gejala, count) in enumerate(gejala_counts.items(), 1):
                f.write(f"{idx}. {gejala}: {count} kali\n")
        else:
            f.write("Tidak ada gejala terdeteksi\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write("SELESAI\n")
        f.write("=" * 80 + "\n")
    
    print(f"✓ Laporan summary tersimpan: {OUTPUT_SUMMARY}")


if __name__ == "__main__":
    try:
        process_excel_with_nlp()
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()