import pandas as pd

# Baca file CSV
df = pd.read_csv('data_tweet_obat_converted.csv')

print("=" * 80)
print("ANALISIS DUPLIKAT DI data_tweet_obat_converted.csv")
print("=" * 80)

# Cek duplikat berdasarkan tweet_id_original
dup_id = df[df.duplicated(subset=['tweet_id_original'], keep=False)]
if not dup_id.empty:
    print(f"\n❌ DITEMUKAN {len(dup_id)} baris dengan tweet_id_original DUPLIKAT:")
    print(dup_id[['tweet_id_original', 'tweet_text']].to_string(index=False))
else:
    print("\n✅ Tidak ada tweet_id_original yang duplikat")

# Cek duplikat berdasarkan tweet_text
dup_text = df[df.duplicated(subset=['tweet_text'], keep=False)]
if not dup_text.empty:
    print(f"\n❌ DITEMUKAN {len(dup_text)} baris dengan tweet_text DUPLIKAT:")
    print(dup_text[['tweet_id_original', 'tweet_text']].to_string(index=False))
else:
    print("\n✅ Tidak ada tweet_text yang duplikat")

# Cek duplikat berdasarkan kombinasi tweet_id_original dan tweet_text
dup_both = df[df.duplicated(subset=['tweet_id_original', 'tweet_text'], keep=False)]
if not dup_both.empty:
    print(f"\n❌ DITEMUKAN {len(dup_both)} baris yang DUPLIKAT (id + text):")
    print(dup_both[['tweet_id_original', 'tweet_text']].to_string(index=False))
else:
    print("\n✅ Tidak ada baris yang duplikat secara keseluruhan")

print(f"\n📊 Total baris dalam file: {len(df)}")
print("=" * 80)