import xlsxwriter


def _write_table(workbook, worksheet, headers, rows):
    header_fmt = workbook.add_format({"bold": True, "bg_color": "#E9EEF5", "border": 1})
    cell_fmt = workbook.add_format({"border": 1})

    for col, h in enumerate(headers):
        worksheet.write(0, col, h, header_fmt)

    for r_idx, row in enumerate(rows, start=1):
        for c_idx, val in enumerate(row):
            worksheet.write(r_idx, c_idx, val, cell_fmt)


def build_dashboard_workbook(output_stream, karakteristik, gejala, kinerja, tren_postingan=None, evaluasi_model=None, dataset_summary=None, raw_data=None):
    workbook = xlsxwriter.Workbook(output_stream, {"in_memory": True, "nan_inf_to_errors": True})

    # Sheet 1 - Karakteristik
    ws1 = workbook.add_worksheet("Karakteristik")
    headers1 = ["obat_target", "total_unggahan", "total_laporan_eso", "persentase_eso"]
    rows1 = [
        [d.get("obat_target"), d.get("total_unggahan", 0), d.get("total_laporan_eso", 0), float(d.get("persentase_eso", 0) or 0)]
        for d in karakteristik
    ]
    _write_table(workbook, ws1, headers1, rows1)
    ws1.set_column(0, 0, 18)
    ws1.set_column(1, 3, 20)

    if rows1:
        chart1 = workbook.add_chart({"type": "column"})
        chart1.add_series(
            {
                "name": "Persentase ESO",
                "categories": ["Karakteristik", 1, 0, len(rows1), 0],
                "values": ["Karakteristik", 1, 3, len(rows1), 3],
            }
        )
        chart1.set_title({"name": "Persentase ESO per Obat"})
        ws1.insert_chart("F2", chart1)

    # Sheet 2 - Gejala Populer
    ws2 = workbook.add_worksheet("Gejala Populer")
    headers2 = ["obat_target", "jenis_gejala", "frekuensi"]
    rows2 = [[d.get("obat_target"), d.get("jenis_gejala"), d.get("frekuensi", 0)] for d in gejala]
    _write_table(workbook, ws2, headers2, rows2)
    ws2.set_column(0, 1, 24)
    ws2.set_column(2, 2, 12)

    if rows2:
        chart2 = workbook.add_chart({"type": "bar"})
        chart2.add_series(
            {
                "name": "Frekuensi Gejala",
                "categories": ["Gejala Populer", 1, 1, len(rows2), 1],
                "values": ["Gejala Populer", 1, 2, len(rows2), 2],
            }
        )
        chart2.set_title({"name": "Top Gejala Populer"})
        ws2.insert_chart("E2", chart2)

    # Sheet 3 - Kinerja Sistem
    ws3 = workbook.add_worksheet("Kinerja Sistem")
    headers3 = ["obat_target", "accuracy", "precision", "sensitivity", "f1_score"]
    rows3 = [
        [
            d.get("obat_target"),
            float(d.get("accuracy", 0) or 0),
            float(d.get("precision", 0) or 0),
            float(d.get("sensitivity", 0) or 0),
            float(d.get("f1_score", 0) or 0),
        ]
        for d in kinerja
    ]
    _write_table(workbook, ws3, headers3, rows3)
    ws3.set_column(0, 4, 16)

    if rows3:
        for idx, metric in enumerate(["accuracy", "precision", "sensitivity", "f1_score"], start=1):
            chart_series = {
                "name": metric,
                "categories": ["Kinerja Sistem", 1, 0, len(rows3), 0],
                "values": ["Kinerja Sistem", 1, idx, len(rows3), idx],
            }
            if idx == 1:
                chart3 = workbook.add_chart({"type": "column"})
            chart3.add_series(chart_series)
        chart3.set_title({"name": "Perbandingan Metrik Kinerja"})
        ws3.insert_chart("G2", chart3)

    # Sheet 4 - Tren Postingan Bulanan
    if tren_postingan:
        ws4 = workbook.add_worksheet("Tren Postingan Bulanan")
        headers4 = ["bulan", "total_postingan", "total_eso", "total_non_eso", "total_unlabeled"]
        rows4 = [
            [d.get("bulan"), d.get("total_postingan", 0), d.get("total_eso", 0), d.get("total_non_eso", 0), d.get("total_unlabeled", 0)]
            for d in tren_postingan
        ]
        _write_table(workbook, ws4, headers4, rows4)
        ws4.set_column(0, 0, 15)
        ws4.set_column(1, 4, 18)

        if rows4:
            chart4 = workbook.add_chart({"type": "column"})
            chart4.add_series(
                {
                    "name": "ESO",
                    "categories": ["Tren Postingan Bulanan", 1, 0, len(rows4), 0],
                    "values": ["Tren Postingan Bulanan", 1, 2, len(rows4), 2],
                    "fill": {"color": "#f59e0b"},
                }
            )
            chart4.add_series(
                {
                    "name": "Non-ESO",
                    "categories": ["Tren Postingan Bulanan", 1, 0, len(rows4), 0],
                    "values": ["Tren Postingan Bulanan", 1, 3, len(rows4), 3],
                    "fill": {"color": "#3b82f6"},
                }
            )
            chart4.set_title({"name": "Tren Postingan Bulanan (ESO vs Non-ESO)"})
            ws4.insert_chart("G2", chart4)

    # Sheet 5 - Evaluasi Model
    if evaluasi_model:
        ws5 = workbook.add_worksheet("Evaluasi Model")
        headers5 = ["obat_target", "TP", "TN", "FP", "FN", "Total", "Accuracy", "Precision", "Sensitivity", "F1 Score"]
        rows5 = [
            [
                d.get("obat_target"),
                d.get("tp", 0),
                d.get("tn", 0),
                d.get("fp", 0),
                d.get("fn", 0),
                d.get("total", 0),
                float(d.get("accuracy", 0) or 0),
                float(d.get("precision", 0) or 0),
                float(d.get("sensitivity", 0) or 0),
                float(d.get("f1_score", 0) or 0),
            ]
            for d in evaluasi_model
        ]
        _write_table(workbook, ws5, headers5, rows5)
        ws5.set_column(0, 0, 15)
        ws5.set_column(1, 6, 10)
        ws5.set_column(7, 9, 12)

    # Sheet 6 - Dataset Penelitian
    if dataset_summary:
        ws6 = workbook.add_worksheet("Dataset Penelitian")
        headers6 = ["No", "Keterangan", "Jumlah"]
        rows6 = [
            [1, "Total tweet hasil crawling", dataset_summary.get("total_crawled", 0)],
            [2, "Tweet relevan (ESO)", dataset_summary.get("relevan", 0)],
            [3, "Tweet tidak relevan (Non-ESO)", dataset_summary.get("tidak_relevan", 0)],
        ]
        _write_table(workbook, ws6, headers6, rows6)
        ws6.set_column(0, 0, 5)
        ws6.set_column(1, 1, 40)
        ws6.set_column(2, 2, 15)

    # Sheet 7 - Data Table (Raw Data)
    if raw_data:
        ws7 = workbook.add_worksheet("Data Table")
        headers7 = [
            "No",
            "Tweet ID Original",
            "Tweet Text",
            "Created At",
            "Obat Target",
            "Tweet Cleaned",
            "Tweet Preprocessed",
            "Label Sistem",
            "Label Manual",
            "Gejala Terdeteksi",
            "Kata Kunci Temporal",
            "Is Verified"
        ]
        rows7 = []
        for idx, row in enumerate(raw_data, start=1):
            rows7.append([
                idx,
                row.get("tweet_id_original", ""),
                row.get("tweet_text", ""),
                row.get("created_at", ""),
                row.get("obat_target", ""),
                row.get("tweet_text_cleaned", ""),
                row.get("tweet_text_preprocessed", ""),
                row.get("label_sistem", ""),
                row.get("label_manual", ""),
                row.get("gejala_terdeteksi", ""),
                row.get("kata_kunci_temporal", ""),
                "Yes" if row.get("is_verified") else "No"
            ])
        _write_table(workbook, ws7, headers7, rows7)
        ws7.set_column(0, 0, 5)  # No
        ws7.set_column(1, 1, 18)  # Tweet ID
        ws7.set_column(2, 2, 50)  # Tweet Text
        ws7.set_column(3, 3, 18)  # Created At
        ws7.set_column(4, 4, 12)  # Obat Target
        ws7.set_column(5, 5, 50)  # Tweet Cleaned
        ws7.set_column(6, 6, 50)  # Tweet Preprocessed
        ws7.set_column(7, 7, 12)  # Label Sistem
        ws7.set_column(8, 8, 12)  # Label Manual
        ws7.set_column(9, 9, 30)  # Gejala Terdeteksi
        ws7.set_column(10, 10, 30)  # Kata Kunci Temporal
        ws7.set_column(11, 11, 10)  # Is Verified
        # Freeze header row
        ws7.freeze_panes(1, 0)

    workbook.close()
