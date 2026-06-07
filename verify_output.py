import pandas as pd

# Baca output Excel
df = pd.read_excel('nlp_labeled_output.xlsx')

print("=" * 80)
print("VERIFIKASI OUTPUT EXCEL")
print("=" * 80)
print(f"\nKolom: {list(df.columns)}")
print(f"\nShape: {df.shape}")

print("\n" + "=" * 80)
print("5 BARIS PERTAMA (ESO jika ada):")
print("=" * 80)

# Cari baris dengan ESO
eso_rows = df[df['NLP_Label'] == 'ESO']
if not eso_rows.empty:
    print(eso_rows.head()[['No', 'Tanggal', 'Obat', 'NLP_Label', 'Key_Words_Found']].to_string())
else:
    print("Tidak ada data ESO")
    print("\n5 Baris pertama:")
    print(df.head()[['No', 'Tanggal', 'Obat', 'NLP_Label']].to_string())

print("\n" + "=" * 80)
print("DISTRIBUSI LABEL:")
print("=" * 80)
print(df['NLP_Label'].value_counts())

print("\n" + "=" * 80)
print("DISTRIBUSI OBAT:")
print("=" * 80)
print(df['Obat'].value_counts())

print("\n" + "=" * 80)
print("CONTOH TWEET DENGAN ESO:")
print("=" * 80)
if not eso_rows.empty:
    for idx, row in eso_rows.head(3).iterrows():
        print(f"\n[{idx}] Obat: {row['Obat']}")
        print(f"Label: {row['NLP_Label']}")
        print(f"Gejala: {row['Key_Words_Found']}")
        print(f"Tweet: {row['Tweet_Asli']}")
        print(f"Cleaned: {row['Tweet_Cleaned']}")
        print("-" * 80)
else:
    print("Tidak ada tweet dengan label ESO")