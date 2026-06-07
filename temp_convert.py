import pandas as pd
from datetime import datetime

# Data input
raw_data = [
    ("31 Mar 2025", "Buat hari ini sih suicide pake 4 butir paracetamol", "parasetamol"),
    ("31 Mar 2025", "paracetamol? atau yang mana para? 🤣", "parasetamol"),
    ("31 Mar 2025", "Paracetamol", "parasetamol"),
    ("31 Mar 2025", "Pake paracetamol aja bro", "parasetamol"),
    ("31 Mar 2025", "Paracetamol. Batuk bisa pake OBH Woods biru. Sedia Strepsils biar mendingan batuknya.", "parasetamol"),
    ("31 Mar 2025", "Pilek banget tapi ga boleh minum obat 🙃 cuma paracetamol doang sama kompres 🙃🙃 cinta deh", "parasetamol"),
    ("31 Mar 2025", "Gapapa, kita akan minum paracetamol besok buat redain sakit kepalanya 😁🙏 ga lagi-lagi gue ngopi malem", "parasetamol"),
    ("31 Mar 2025", "Dayum padahal udah minum paracetamol masih aja kerasa pusingnya. Mau minum 2 butir sehari kah anjrot 😭😭😭", "parasetamol"),
    ("31 Mar 2025", "Day 1 lebaran udah sakit kepala gara-gara panas-panasan 😭😭 makasih paracetamol, tanpa kamu aku ga bisa tidur 🙏🏻", "parasetamol"),
    ("31 Mar 2025", "Wkwkwkwkw paracetamol? Gak ngaruh selama ada nani", "parasetamol"),
    ("06 Mar 2025", "Paracetamol (acetaminophen) adalah obat pereda nyeri yang sangat umum dipakai, tapi beracun buat hati bahkan di dosis standar kalau dipakai lama", "parasetamol"),
    ("11 Jan 2025", "Dosis paracetamol buat wanita seharusnya 650 mg, tapi yang paling banyak dipakai malah 1000 mg, ini nambah risiko keracunan.", "parasetamol"),
    ("08 Mar 2025", "Paracetamol itu obat pereda nyeri dan demam. Mekanismenya belum sepenuhnya jelas, tapi kerjanya di sistem saraf pusat.", "parasetamol"),
    ("22 Jan 2025", "Paracetamol butuh waktu 45 menit sampai 1 jam buat kerja, efeknya biasanya bertahan sekitar 4 jam.", "parasetamol"),
    ("09 Mar 2025", "Kamu bisa kelebihan dosis paracetamol tanpa sadar! Karena kadang dia 'tersembunyi' di obat-obat lain.", "parasetamol"),
    ("13 Feb 2025", "Paracetamol adalah anak kucing umur 45 hari... butuh keluarga selamanya buat diadopsi.", "parasetamol"),
    ("03 Feb 2025", "Bahaya penyalahgunaan paracetamol terhadap hati.", "parasetamol"),
    ("02 Jan 2025", "Jangan minum paracetamol melebihi dosis maksimal. Itu beracun buat hati.", "parasetamol"),
    ("26 Feb 2025", "Penggunaan paracetamol saat hamil berisiko menyebabkan ADHD pada anak.", "parasetamol"),
    ("31 Mar 2025", "Sakit kepala banget, minum paracetamol tapi belum reda", "parasetamol"),
    ("30 Mar 2025", "Demam pilek cuma paracetamol + istirahat udah cukup", "parasetamol"),
    ("28 Mar 2025", "Hati-hati ya, paracetamol jangan lebih dari 4 gram sehari", "parasetamol"),
    ("25 Mar 2025", "Paracetamol itu aman kalau sesuai dosis", "parasetamol"),
    ("20 Mar 2025", "Udah minum paracetamol tapi masih pusing", "parasetamol"),
    ("15 Mar 2025", "Jangan biasakan minum paracetamol setiap hari tanpa konsultasi", "parasetamol"),
    ("10 Mar 2025", "Lebaran panas-panasan, sakit kepala, paracetamol jadi andalan", "parasetamol"),
    ("05 Mar 2025", "Paracetamol aman buat ibu hamil asal dosis tepat", "parasetamol"),
    ("01 Mar 2025", "Di rumah sakit paracetamol paling sering diresepkan", "parasetamol"),
    ("25 Feb 2025", "Paracetamol 500mg, 1 tablet tiap 8 jam", "parasetamol"),
    ("20 Feb 2025", "Overdosis paracetamol bisa rusak hati permanen", "parasetamol"),
    ("15 Feb 2025", "Pilek + demam = paracetamol + air hangat", "parasetamol"),
    ("10 Feb 2025", "Jangan minum paracetamol bareng alkohol", "parasetamol"),
    ("05 Feb 2025", "Sakit gigi parah, paracetamol cuma bantu sementara", "parasetamol"),
    ("01 Feb 2025", "Cek dulu komposisi obat, jangan sampai double paracetamol", "parasetamol"),
    ("28 Jan 2025", "Paracetamol turunin demam, tapi bukan obat penyebabnya", "parasetamol"),
    ("25 Jan 2025", "Setelah olahraga otot pegal, paracetamol boleh kok", "parasetamol"),
    ("20 Jan 2025", "Paracetamol kategori B, relatif aman di kehamilan", "parasetamol"),
    ("15 Jan 2025", "Paracetamol sirup buat anak sesuai berat badan", "parasetamol"),
    ("10 Jan 2025", "Migrain ga sembuh sama paracetamol biasa", "parasetamol"),
    ("05 Jan 2025", "Istirahat + paracetamol + minum air = combo sakit ringan", "parasetamol"),
    ("03 Jan 2025", "Baru bangun tidur langsung minum paracetamol", "parasetamol"),
    ("02 Jan 2025", "Malam-malam sakit gigi, cari paracetamol di rumah", "parasetamol"),
    ("31 Jan 2025", "Persiapan lebaran stok paracetamol jangan lupa", "parasetamol"),
    ("27 Jan 2025", "Paracetamol + ibuprofen boleh bergantian", "parasetamol"),
    ("22 Jan 2025", "Paracetamol ga ngaruh buat migrain berat", "parasetamol"),
    ("18 Jan 2025", "Flu berat 3 hari, paracetamol tiap 6 jam", "parasetamol"),
    ("12 Jan 2025", "Minum paracetamol pas hamil trimester 1 oke aja", "parasetamol"),
    ("08 Jan 2025", "Jangan kasih paracetamol ke bayi di bawah 3 bulan", "parasetamol"),
    ("05 Jan 2025", "Badan pegal semua, paracetamol + kompres hangat", "parasetamol"),
    ("01 Jan 2025", "Tahun baru langsung flu, paracetamol jadi penyelamat", "parasetamol")
]

# Parse dan konversi data
converted_data = []
for i, (date_str, tweet_text, obat_target) in enumerate(raw_data, start=31):
    # Konversi tanggal format "31 Mar 2025" -> "2025-03-31 00:00:00"
    dt = datetime.strptime(date_str, "%d %b %Y")
    created_at = dt.strftime("%Y-%m-%d %H:%M:%S")
    
    # Generate tweet_id_original
    tweet_id = f"real_{dt.strftime('%Y%m%d')}_{i:04d}"
    
    converted_data.append({
        "tweet_id_original": tweet_id,
        "tweet_text": tweet_text,
        "created_at": created_at,
        "obat_target": obat_target,
        "label_manual": "-"
    })

# Buat DataFrame dan tampilkan
df = pd.DataFrame(converted_data)
print("=" * 80)
print("HASIL KONVERSI (Copy seluruh output di bawah ini):")
print("=" * 80)
print(df.to_csv(index=False))
print("=" * 80)
print(f"Total baris: {len(df)}")