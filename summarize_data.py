import pandas as pd
import json

# Baca file Excel
file_path = 'real_data_tweet.xlsx'
df = pd.read_excel(file_path)

print("=" * 80)
print("RINGKASAN DATA LENGKAP")
print("=" * 80)

print(f"\n1. INFORMASI UMUM")
print(f"   - Total Baris: {len(df)}")
print(f"   - Total Kolom: {len(df.columns)}")
print(f"   - Nama Kolom: {list(df.columns)}")

print(f"\n2. DISTRIBUSI KATEGORI OBAT")
obat_counts = df['Obat'].value_counts()
for obat, count in obat_counts.items():
    print(f"   - {obat}: {count} tweet ({count/len(df)*100:.1f}%)")

print(f"\n3. DISTRIBUSI TANGGAL")
df['Tanggal'] = pd.to_datetime(df['Tanggal'])
print(f"   - Tanggal Terawal: {df['Tanggal'].min().strftime('%Y-%m-%d')}")
print(f"   - Tanggal Terakhir: {df['Tanggal'].max().strftime('%Y-%m-%d')}")

print(f"\n4. JUMLAH TWEET PER BULAN (2025)")
monthly_counts = df.groupby(df['Tanggal'].dt.month).size()
bulan_nama = {1:'Jan', 2:'Feb', 3:'Mar', 4:'Apr', 5:'Mei', 6:'Jun', 
              7:'Jul', 8:'Ags', 9:'Sep', 10:'Okt', 11:'Nov', 12:'Des'}
for bulan in range(1, 13):
    count = monthly_counts.get(bulan, 0)
    if count > 0:
        print(f"   - {bulan_nama[bulan]}: {count} tweet")

print(f"\n5. TOP 10 USERNAME DENGAN TWEET TERBANYAK")
top_users = df['Username'].value_counts().head(10)
for idx, (username, count) in enumerate(top_users.items(), 1):
    print(f"   {idx}. {username}: {count} tweet")

print(f"\n6. STATISTIK PANJANG TWEET")
df['Panjang_Tweet'] = df['Tweet_Asli'].str.len()
print(f"   - Rata-rata: {df['Panjang_Tweet'].mean():.1f} karakter")
print(f"   - Terpendek: {df['Panjang_Tweet'].min()} karakter")
print(f"   - Terpanjang: {df['Panjang_Tweet'].max()} karakter")

print(f"\n7. CONTOH TWEET SETIAP KATEGORI")
for obat in df['Obat'].unique():
    print(f"\n   {obat}:")
    sample = df[df['Obat'] == obat]['Tweet_Asli'].head(3)
    for idx, tweet in enumerate(sample, 1):
        print(f"      {idx}. {tweet[:100]}{'...' if len(tweet) > 100 else ''}")

print("\n" + "=" * 80)
print("SELESAI!")
print("=" * 80)