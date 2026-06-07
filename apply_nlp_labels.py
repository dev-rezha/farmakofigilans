import pandas as pd
import re

# Kamus Kata Kunci dari nlp_farmako.py
KAMUS_OBAT = ['parasetamol', 'paracetamol', 'pct', 'ibuprofen', 'proris', 'ctm', 'chlorpheniramine']
KAMUS_GEJALA = ['mual', 'muntah', 'pusing', 'pening', 'kliyengan', 'gatal', 'ruam', 'bintik', 
                'perih lambung', 'ulu hati', 'asam lambung', 'ngantuk', 'tepar', 'lemes',
                'diare', 'mencret', 'sesak', 'jantung berdebar', 'berdebar', 'biduran',
                'merah merah', 'iritasi', 'nyeri lambung', 'sakit perut', 'pucat',
                'alergi', 'bengkak', 'tenggorokan bengkak', 'muntah darah', 'nafsu makan hilang',
                'hilang nafsu makan', 'nafsu makan turun', 'nggak enak badan', 'tidak enak badan',
                'ga enak badan', 'gak enak badan', 'mulut kering', 'pucet', 'mual muntah',
                'badan lemas', 'ruam kecil']
KAMUS_TEMPORAL = ['abis', 'habis', 'setelah', 'sehabis', 'tiap', 'gara', 'bikin', 'langsung',
                  'usai', 'seusai', 'pasca', 'baru minum', 'udah minum', 'habis minum',
                  'tadi minum', 'barusan minum', 'malem ini minum', 'malam ini minum',
                  'siang tadi minum', 'sore ini minum', 'td minum']
KAMUS_KAUSAL = ['menimbulkan', 'menyebabkan', 'akibat', 'efek samping', 'reaksi', 'alhasil']
KAMUS_NEGASI = ['adalah', 'merupakan', 'jual', 'harga', 'promo', 'artikel']

def clean_text(text):
    """Bersihkan teks dari URL, mentions, hashtags, dan karakter khusus."""
    text = text.lower()
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    text = re.sub(r'\@\w+|\#', '', text)
    text = re.sub(r'[^\w\s]', '', text)
    return text.strip()

def normalize_informal_text(text):
    """Normalisasi ringan untuk variasi bahasa informal."""
    replacements = {
        ' nggak ': ' tidak ',
        ' gak ': ' tidak ',
        ' ga ': ' tidak ',
        ' ngga ': ' tidak ',
        ' ngk ': ' tidak ',
        ' td ': ' tadi ',
        ' bgt ': ' banget ',
        ' krn ': ' karena ',
    }
    normalized = f" {text} "
    for src, dst in replacements.items():
        normalized = normalized.replace(src, dst)
    return normalized.strip()

def _contains_phrase(text, phrase):
    """Cek frasa dengan word boundary agar tidak mudah false-positive substring."""
    pattern = r'\b' + re.escape(phrase) + r'\b'
    return re.search(pattern, text) is not None

def _find_matches(text, dictionary):
    return [item for item in dictionary if _contains_phrase(text, item)]

def classify_tweet(cleaned_text):
    """Klasifikasi tweet berdasarkan rule-based dari nlp_farmako.py"""
    normalized_text = normalize_informal_text(cleaned_text)
    
    obat_ditemukan = _find_matches(normalized_text, KAMUS_OBAT)
    gejala_ditemukan = _find_matches(normalized_text, KAMUS_GEJALA)
    temporal_ditemukan = _find_matches(normalized_text, KAMUS_TEMPORAL)
    kausal_ditemukan = _find_matches(normalized_text, KAMUS_KAUSAL)
    has_negasi = any(neg in normalized_text for neg in KAMUS_NEGASI)
    
    has_obat = len(obat_ditemukan) > 0
    has_temporal = len(temporal_ditemukan) > 0
    has_kausal = len(kausal_ditemukan) > 0
    
    if has_negasi:
        return 'Non-ESO', []
    elif has_obat and gejala_ditemukan and has_temporal:
        return 'ESO', gejala_ditemukan
    elif has_obat and gejala_ditemukan and has_kausal:
        # tambahan aman: pola kausal eksplisit walau temporal tidak tertangkap
        return 'ESO', gejala_ditemukan
    elif has_obat and len(gejala_ditemukan) >= 2:
        # fallback aman: gejala kuat meski temporal implisit tidak tertangkap kamus
        return 'ESO', gejala_ditemukan
    else:
        return 'Non-ESO', []

# Baca file CSV
print("Membaca file data_tweet_obat_converted.csv...")
df = pd.read_csv('data_tweet_obat_converted.csv')

# Konversi kolom label_manual ke string/object untuk menghindari error dtype
df['label_manual'] = df['label_manual'].astype('object')

print(f"Total rows: {len(df)}")
print("\nMemproses klasifikasi NLP...\n")

# Proses klasifikasi
eso_count = 0
non_eso_count = 0

for idx, row in df.iterrows():
    tweet_text = row['tweet_text']
    
    # Bersihkan dan klasifikasi
    cleaned_text = clean_text(tweet_text)
    label, gejala = classify_tweet(cleaned_text)
    
    # Update label_manual
    df.at[idx, 'label_manual'] = label
    
    # Hitung statistik
    if label == 'ESO':
        eso_count += 1
        print(f"Row {idx+1}: ESO - {tweet_text[:60]}...")
    else:
        non_eso_count += 1

# Simpan hasil
output_filename = 'data_tweet_obat_converted.csv'
df.to_csv(output_filename, index=False)

print(f"\n" + "="*60)
print(f"✅ Selesai! Hasil disimpan ke {output_filename}")
print(f"="*60)
print(f"\n📊 Statistik Klasifikasi:")
print(f"   - ESO (Efek Samping Obat):     {eso_count} ({eso_count/len(df)*100:.1f}%)")
print(f"   - Non-ESO:                      {non_eso_count} ({non_eso_count/len(df)*100:.1f}%)")
print(f"   - Total:                        {len(df)}")
print("\n" + "="*60)

# Tampilkan sample hasil
print("\n📋 Sample hasil (ESO):")
eso_samples = df[df['label_manual'] == 'ESO'].head(3)
for idx, row in eso_samples.iterrows():
    print(f"   - {row['tweet_text'][:70]}...")

print("\n📋 Sample hasil (Non-ESO):")
non_eso_samples = df[df['label_manual'] == 'Non-ESO'].head(3)
for idx, row in non_eso_samples.iterrows():
    print(f"   - {row['tweet_text'][:70]}...")

print("\nDONE!")