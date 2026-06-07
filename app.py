import os
from datetime import datetime
from io import BytesIO
from werkzeug.utils import secure_filename

from flask import Flask, jsonify, render_template, request, send_file

from services.csv_data import (
    get_evaluasi_model,
    get_karakteristik,
    get_gejala_populer,
    get_kinerja_sistem,
    get_tren_postingan_bulanan,
    get_unique_obats,
    process_uploaded_csv,
    get_csv_summary,
    get_dataset_summary,
    initialize_default_data,
    get_all_raw_data,
    fill_mock_label_manual,
)
from services.export_excel import build_dashboard_workbook


app = Flask(__name__)


@app.route("/")
def dashboard_page():
    return render_template("dashboard.html")


@app.route("/api/dashboard")
def dashboard_data():
    try:
        obat = request.args.get("obat", "all")
        top_n = int(request.args.get("top_n", 10))

        karakteristik = get_karakteristik(obat)
        gejala = get_gejala_populer(obat, top_n)
        kinerja = get_kinerja_sistem(obat)
        evaluasi_model = get_evaluasi_model(obat)
        tren_postingan_bulanan = get_tren_postingan_bulanan(obat)

        total_unggahan = sum(item["total_unggahan"] for item in karakteristik)
        total_eso = sum(item["total_laporan_eso"] for item in karakteristik)
        persentase_eso = round((total_eso / total_unggahan) * 100, 2) if total_unggahan else 0

        return jsonify(
            {
                "filters": {"obat": obat, "top_n": top_n},
                "kpi": {
                    "total_unggahan": total_unggahan,
                    "total_laporan_eso": total_eso,
                    "persentase_eso": persentase_eso,
                },
                "karakteristik": karakteristik,
                "gejala_populer": gejala,
                "kinerja_sistem": kinerja,
                "evaluasi_model": evaluasi_model,
                "tren_postingan_bulanan": tren_postingan_bulanan,
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "source": "CSV Data File",
            }
        )
    except Exception as e:
        return jsonify({"error": f"Gagal mengambil data dashboard: {str(e)}"}), 500


@app.route("/api/export")
def export_excel():
    try:
        obat = request.args.get("obat", "all")
        top_n = int(request.args.get("top_n", 10))

        karakteristik = get_karakteristik(obat)
        gejala = get_gejala_populer(obat, top_n)
        kinerja = get_kinerja_sistem(obat)
        tren_postingan = get_tren_postingan_bulanan(obat)
        evaluasi_model = get_evaluasi_model(obat)
        dataset_summary = get_dataset_summary()
        raw_data = get_all_raw_data(obat)

        output = BytesIO()
        build_dashboard_workbook(output, karakteristik, gejala, kinerja, tren_postingan, evaluasi_model, dataset_summary, raw_data)
        output.seek(0)

        filename = f"farmakovigilans_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except Exception as e:
        return jsonify({"error": f"Gagal export Excel: {str(e)}"}), 500



# Configure upload folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "data", "uploads")
ALLOWED_EXTENSIONS = {"csv"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB max file size


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/api/template/download")
def download_template():
    """Download current CSV data."""
    from services.csv_data import CSV_FILE_PATH
    return send_file(
        CSV_FILE_PATH,
        as_attachment=True,
        download_name="data_farmakovigilans.csv",
        mimetype="text/csv",
    )


@app.route("/api/upload", methods=["POST"])
def upload_csv():
    """Upload and process CSV file with NLP."""
    if "file" not in request.files:
        return jsonify({"error": "Tidak ada file yang diupload"}), 400
    
    file = request.files["file"]
    
    if file.filename == "":
        return jsonify({"error": "Tidak ada file yang dipilih"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({"error": "Hanya file CSV yang diperbolehkan"}), 400
    
    try:
        # Save to temporary location for processing
        filename = secure_filename(file.filename)
        temp_path = os.path.join(app.config["UPLOAD_FOLDER"], "temp_" + filename)
        file.save(temp_path)
        
        # Process CSV with NLP
        success, message, processed_count = process_uploaded_csv(temp_path)
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        if not success:
            return jsonify({"error": message}), 400
        
        # Get summary of current data
        summary = get_csv_summary()
        
        return jsonify({
            "success": True,
            "message": message,
            "processed_count": processed_count,
            "summary": summary
        })
    
    except Exception as e:
        return jsonify({"error": f"Gagal mengupload file: {str(e)}"}), 500


@app.route("/api/data/summary")
def data_summary():
    """Get summary of current CSV data."""
    try:
        summary = get_csv_summary()
        return jsonify(summary)
    except Exception as e:
        return jsonify({"error": f"Gagal mengambil summary: {str(e)}"}), 500


@app.route("/api/data/obats")
def data_obats():
    """Get list of unique obats from CSV."""
    try:
        obats = get_unique_obats()
        return jsonify({"obats": obats})
    except Exception as e:
        return jsonify({"error": f"Gagal mengambil daftar obat: {str(e)}"}), 500


@app.route("/api/dataset/summary")
def dataset_summary():
    """Get dataset summary for research table."""
    try:
        summary = get_dataset_summary()
        return jsonify(summary)
    except Exception as e:
        return jsonify({"error": f"Gagal mengambil dataset summary: {str(e)}"}), 500


if __name__ == "__main__":
    # Initialize default data if not exists
    initialize_default_data()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
