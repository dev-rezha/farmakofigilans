#!/usr/bin/env python
"""Verifikasi label_manual sudah terisi."""

import pandas as pd
from services.csv_data import CSV_FILE_PATH

df = pd.read_csv(CSV_FILE_PATH)

print("=" * 50)
print("VERIFIKASI label_manual")
print("=" * 50)
print(f"\nTotal Data: {len(df)}")
print(f"label_manual terisi: {df['label_manual'].notna().sum()}")
print(f"label_manual kosong: {df['label_manual'].isna().sum()}")

print("\nDistribusi label_sistem:")
print(df['label_sistem'].value_counts())

print("\nDistribusi label_manual:")
print(df['label_manual'].value_counts())

print("\nConfusion Matrix:")
cm = pd.crosstab(df['label_sistem'], df['label_manual'], margins=True)
print(cm)

print("\nPerbandingan label_sistem vs label_manual:")
mismatch = df[df['label_sistem'] != df['label_manual']]
print(f"Jumlah mismatch: {len(mismatch)}")
if len(mismatch) > 0:
    print("\nContoh mismatch (5 pertama):")
    for idx, row in mismatch.head(5).iterrows():
        print(f"  [{idx}] label_sistem={row['label_sistem']}, label_manual={row['label_manual']}, obat={row['obat_target']}")