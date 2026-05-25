import xlsxwriter


def _write_table(workbook, worksheet, headers, rows):
    header_fmt = workbook.add_format({"bold": True, "bg_color": "#E9EEF5", "border": 1})
    cell_fmt = workbook.add_format({"border": 1})

    for col, h in enumerate(headers):
        worksheet.write(0, col, h, header_fmt)

    for r_idx, row in enumerate(rows, start=1):
        for c_idx, val in enumerate(row):
            worksheet.write(r_idx, c_idx, val, cell_fmt)


def build_dashboard_workbook(output_stream, karakteristik, gejala, kinerja):
    workbook = xlsxwriter.Workbook(output_stream, {"in_memory": True})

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

    workbook.close()
