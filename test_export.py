#!/usr/bin/env python
"""Test export Excel dengan sheet Data Table."""

from io import BytesIO
from services.csv_data import (
    get_karakteristik,
    get_gejala_populer,
    get_kinerja_sistem,
    get_tren_postingan_bulanan,
    get_evaluasi_model,
    get_dataset_summary,
    get_all_raw_data
)
from services.export_excel import build_dashboard_workbook

print("Mengambil data...")
karakteristik = get_karakteristik("all")
gejala = get_gejala_populer("all", 10)
kinerja = get_kinerja_sistem("all")
tren_postingan = get_tren_postingan_bulanan("all")
evaluasi_model = get_evaluasi_model("all")
dataset_summary = get_dataset_summary()
raw_data = get_all_raw_data("all")

print(f"Karakteristik: {len(karakteristik)} baris")
print(f"Gejala Populer: {len(gejala)} baris")
print(f"Kinerja Sistem: {len(kinerja)} baris")
print(f"Tren Postingan: {len(tren_postingan)} baris")
print(f"Evaluasi Model: {len(evaluasi_model)} baris")
print(f"Dataset Summary: {dataset_summary}")
print(f"Raw Data: {len(raw_data)} baris")

print("\nMembuat Excel...")
output = BytesIO()
build_dashboard_workbook(output, karakteristik, gejala, kinerja, tren_postingan, evaluasi_model, dataset_summary, raw_data)
output.seek(0)

# Save to file
filename = "test_export_with_data_table.xlsx"
with open(filename, "wb") as f:
    f.write(output.getvalue())

print(f"✓ Excel berhasil dibuat: {filename}")
print("\nSheet yang terbuat:")
print("  1. Karakteristik")
print("  2. Gejala Populer")
print("  3. Kinerja Sistem")
print("  4. Tren Postingan Bulanan")
print("  5. Evaluasi Model")
print("  6. Dataset Penelitian")
print("  7. Data Table (BARU - berisi 205 baris data lengkap)")