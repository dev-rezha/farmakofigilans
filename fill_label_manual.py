#!/usr/bin/env python
"""Script untuk mengisi label_manual dengan simulasi ahli."""

from services.csv_data import fill_mock_label_manual

if __name__ == "__main__":
    print("Mengisi label_manual dengan simulasi ahli...")
    success, message = fill_mock_label_manual()
    
    if success:
        print(f"✓ {message}")
    else:
        print(f"✗ {message}")