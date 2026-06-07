import pandas as pd
import json

# Baca file Excel
file_path = 'real_data_tweet.xlsx'

# Cek semua sheet yang ada
xl_file = pd.ExcelFile(file_path)
print("=" * 80)
print("NAMA SHEET DALAM FILE:")
print("=" * 80)
for sheet_name in xl_file.sheet_names:
    print(f"- {sheet_name}")

print("\n" + "=" * 80)
print("ISI LENGKAP DATA:")
print("=" * 80)

# Baca setiap sheet dan tampilkan isinya
for sheet_name in xl_file.sheet_names:
    df = pd.read_excel(file_path, sheet_name=sheet_name)
    
    print(f"\n{'=' * 80}")
    print(f"SHEET: {sheet_name}")
    print(f"{'=' * 80}")
    
    print(f"\nDimensi: {df.shape[0]} baris × {df.shape[1]} kolom")
    print(f"\nNama kolom: {list(df.columns)}")
    
    print(f"\nTipe data:")
    print(df.dtypes)
    
    print(f"\nPreview Data (5 baris pertama):")
    print(df.head().to_string())
    
    print(f"\nPreview Data (5 baris terakhir):")
    print(df.tail().to_string())
    
    # Simpan ke JSON untuk kemudahan pembacaan
    json_file = f"{sheet_name}_data.json"
    df.to_json(json_file, orient='records', force_ascii=False, indent=2)
    print(f"\nData juga disimpan ke: {json_file}")
    
    # Tampilkan semua data dalam format yang mudah dibaca
    print(f"\n{'=' * 80}")
    print(f"SEMUA DATA DALAM SHEET '{sheet_name}':")
    print(f"{'=' * 80}")
    for idx, row in df.iterrows():
        print(f"\n[Baris {idx + 1}]")
        for col in df.columns:
            print(f"  {col}: {row[col]}")

print("\n" + "=" * 80)
print("SELESAI!")
print("=" * 80)