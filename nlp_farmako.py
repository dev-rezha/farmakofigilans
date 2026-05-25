import pandas as pd
import psycopg2
import re
import os
import requests
import time
from datetime import datetime, timezone

# 1. Konfigurasi koneksi database (Sudah disesuaikan dengan profil DBeaver)
DB_CONFIG = {
    "dbname": "postgres",
    "user": "postgres",
    "password": "Raffiandhik4",
    "host": "localhost",
    "port": "5432"
}

# 1b. Konfigurasi API X (Recent Search / Gratis)
# Catatan: API gratis tidak mendukung full-archive historis Jan-Des 2025.
# Fallback token sesuai permintaan user (tetap disarankan pakai env var)
X_BEARER_TOKEN = os.getenv("X_BEARER_TOKEN", "AAAAAAAAAAAAAAAAAAAAAJW49QEAAAAA12ueo4Hu9luimQ7FDlSgupp%2B6Zk%3DXcaRSslagirwfMtvAcOp2JzpOsvdnlueHsya24YCOKF1YvvVdX")
X_API_URL = "https://api.twitter.com/2/tweets/search/recent"
MAX_TWEETS = int(os.getenv("X_MAX_TWEETS", "200"))
DATA_SOURCE = os.getenv("DATA_SOURCE", "api").lower()  # api | csv
CSV_INPUT_PATH = os.getenv("CSV_INPUT_PATH", "sample_tweets_manual.csv")

OBAT_TARGET_ALLOWED = {
    "parasetamol": "Parasetamol",
    "paracetamol": "Parasetamol",
    "ibuprofen": "Ibuprofen",
    "ctm": "CTM",
}

# Query farmakovigilans sederhana (dapat disesuaikan)
X_QUERY = os.getenv(
    "X_QUERY",
    "(parasetamol OR paracetamol OR pct OR ibuprofen OR proris OR ctm OR chlorpheniramine) lang:id -is:retweet"
)

# 2. Kamus Kata Kunci (Dictionary)
KAMUS_OBAT = ['parasetamol', 'paracetamol', 'pct', 'ibuprofen', 'proris', 'ctm', 'chlorpheniramine']
KAMUS_GEJALA = ['mual', 'muntah', 'pusing', 'pening', 'kliyengan', 'gatal', 'ruam', 'bintik', 
                'perih lambung', 'ulu hati', 'asam lambung', 'ngantuk', 'tepar', 'lemes',
                'diare', 'mencret', 'sesak', 'jantung berdebar', 'berdebar', 'biduran',
                'merah merah', 'iritasi', 'nyeri lambung', 'sakit perut', 'pucat',
                'alergi', 'bengkak', 'tenggorokan bengkak', 'muntah darah', 'nafsu makan hilang',
                'hilang nafsu makan', 'nafsu makan turun', 'nggak enak badan', 'tidak enak badan',
                'ga enak badan', 'gak enak badan', 'mulut kering', 'pucet', 'mual muntah',
                'badan lemas', 'ruam kecil']
KAMUS_TEMPORAL = ['abis', 'habis', 'setelah', 'sehabis', 'tiap', 'gara', 'bikin', 'langsung',
                  'usai', 'seusai', 'pasca', 'baru minum', 'udah minum', 'habis minum',
                  'tadi minum', 'barusan minum', 'malem ini minum', 'malam ini minum',
                  'siang tadi minum', 'sore ini minum', 'td minum']
KAMUS_KAUSAL = ['menimbulkan', 'menyebabkan', 'akibat', 'efek samping', 'reaksi', 'alhasil']
KAMUS_NEGASI = ['adalah', 'merupakan', 'jual', 'harga', 'promo', 'artikel']

# 3. Fungsi Pra-pemrosesan Teks
def clean_text(text):
    text = text.lower()
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    text = re.sub(r'\@\w+|\#', '', text)
    text = re.sub(r'[^\w\s]', '', text)
    return text.strip()



def normalize_informal_text(text):
    """
    Normalisasi ringan untuk variasi bahasa informal.
    Tidak mengubah tweet asli di DB, hanya dipakai untuk matching rule.
    """
    replacements = {
        ' nggak ': ' tidak ',
        ' gak ': ' tidak ',
        ' ga ': ' tidak ',
        ' ngga ': ' tidak ',
        ' ngk ': ' tidak ',
        ' td ': ' tadi ',
        ' bgt ': ' banget ',
        ' krn ': ' karena ',
    }

    normalized = f" {text} "
    for src, dst in replacements.items():
        normalized = normalized.replace(src, dst)
    return normalized.strip()


def preprocess_text(cleaned_text):
    """
    Placeholder preprocessing lanjutan.
    Tetap mempertahankan flow lama: saat ini menggunakan hasil clean_text.
    """
    return cleaned_text


def _contains_phrase(text, phrase):
    """Cek frasa dengan word boundary agar tidak mudah false-positive substring."""
    pattern = r'\b' + re.escape(phrase) + r'\b'
    return re.search(pattern, text) is not None


def _find_matches(text, dictionary):
    return [item for item in dictionary if _contains_phrase(text, item)]


# 4. Fungsi Logika Klasifikasi Rule-Based
def classify_tweet(cleaned_text):
    normalized_text = normalize_informal_text(cleaned_text)

    obat_ditemukan = _find_matches(normalized_text, KAMUS_OBAT)
    gejala_ditemukan = _find_matches(normalized_text, KAMUS_GEJALA)
    temporal_ditemukan = _find_matches(normalized_text, KAMUS_TEMPORAL)
    kausal_ditemukan = _find_matches(normalized_text, KAMUS_KAUSAL)
    has_negasi = any(neg in normalized_text for neg in KAMUS_NEGASI)

    has_obat = len(obat_ditemukan) > 0
    has_temporal = len(temporal_ditemukan) > 0
    has_kausal = len(kausal_ditemukan) > 0
    
    if has_negasi:
        return 'Non-ESO', []
    elif has_obat and gejala_ditemukan and has_temporal:
        return 'ESO', gejala_ditemukan
    elif has_obat and gejala_ditemukan and has_kausal:
        # tambahan aman: pola kausal eksplisit walau temporal tidak tertangkap
        return 'ESO', gejala_ditemukan
    elif has_obat and len(gejala_ditemukan) >= 2:
        # fallback aman: gejala kuat meski temporal implisit tidak tertangkap kamus
        return 'ESO', gejala_ditemukan
    else:
        return 'Non-ESO', []


# 5. Fungsi Pengambilan Data dari API X (Recent Search)
def fetch_tweets_from_x(query, max_tweets=200):
    if not X_BEARER_TOKEN:
        print("X_BEARER_TOKEN belum diset. Lewati proses koleksi data X.")
        return []

    headers = {
        "Authorization": f"Bearer {X_BEARER_TOKEN}"
    }

    tweets = []
    next_token = None

    while len(tweets) < max_tweets:
        batch_size = min(100, max_tweets - len(tweets))
        params = {
            "query": query,
            "max_results": batch_size,
            "tweet.fields": "created_at,author_id,lang"
        }
        if next_token:
            params["next_token"] = next_token

        resp = requests.get(X_API_URL, headers=headers, params=params, timeout=30)

        # Handling rate-limit dasar
        if resp.status_code == 429:
            print("Rate limit tercapai, tunggu 60 detik...")
            time.sleep(60)
            continue

        if resp.status_code != 200:
            print(f"Gagal ambil data X API: {resp.status_code} - {resp.text}")
            break

        data = resp.json()
        batch = data.get("data", [])
        if not batch:
            break

        tweets.extend(batch)
        next_token = data.get("meta", {}).get("next_token")
        if not next_token:
            break

        time.sleep(1)

    print(f"Berhasil mengambil {len(tweets)} tweet dari API X.")
    return tweets


# 6. Simpan hasil koleksi API X ke PostgreSQL dengan deduplikasi tweet_id_original
def insert_tweets_to_db(tweets):
    if not tweets:
        return 0

    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    inserted = 0
    for tw in tweets:
        tweet_id = tw.get("id")
        tweet_text = tw.get("text", "")
        created_at_raw = tw.get("created_at")

        created_at = None
        if created_at_raw:
            # format ISO X: 2026-05-05T15:00:00.000Z
            created_at = datetime.fromisoformat(created_at_raw.replace("Z", "+00:00")).astimezone(timezone.utc).replace(tzinfo=None)

        # obat_target diisi null dulu agar tidak mengubah flow inti klasifikasi
        insert_query = """
            INSERT INTO public.tweets_farmakovigilans
            (tweet_id_original, tweet_text, created_at, username, obat_target, last_updated)
            VALUES (%s, %s, %s, %s, %s, NOW())
            ON CONFLICT (tweet_id_original) DO NOTHING
        """
        cur.execute(insert_query, (tweet_id, tweet_text, created_at, None, None))
        if cur.rowcount > 0:
            inserted += 1

    conn.commit()
    cur.close()
    conn.close()
    print(f"Berhasil insert {inserted} tweet baru (deduplikasi aktif).")
    return inserted


# 6b. Ingest data manual dari CSV (alternatif saat API X tidak tersedia)
def ingest_csv_to_db(csv_path):
    if not os.path.exists(csv_path):
        print(f"File CSV tidak ditemukan: {csv_path}")
        return 0

    df = pd.read_csv(csv_path)
    required_cols = {"tweet_id_original", "tweet_text"}
    if not required_cols.issubset(set(df.columns)):
        print("CSV wajib memiliki kolom: tweet_id_original, tweet_text")
        return 0

    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    inserted = 0
    for _, row in df.iterrows():
        tweet_id = str(row.get("tweet_id_original", "")).strip()
        tweet_text = str(row.get("tweet_text", "")).strip()
        username = str(row.get("username", "")).strip() or None
        obat_target_raw = str(row.get("obat_target", "")).strip()
        obat_target = OBAT_TARGET_ALLOWED.get(obat_target_raw.lower()) if obat_target_raw else None
        label_manual_raw = row.get("label_manual", None)
        label_manual = None
        if pd.notna(label_manual_raw):
            label_manual_str = str(label_manual_raw).strip()
            if label_manual_str in {"ESO", "Non-ESO"}:
                label_manual = label_manual_str

        created_at_val = row.get("created_at", None)
        created_at = None
        if pd.notna(created_at_val) and str(created_at_val).strip():
            try:
                created_at = pd.to_datetime(created_at_val).to_pydatetime().replace(tzinfo=None)
            except Exception:
                created_at = None

        if not tweet_id or not tweet_text:
            continue

        insert_query = """
            INSERT INTO public.tweets_farmakovigilans
            (tweet_id_original, tweet_text, created_at, username, obat_target, label_manual, last_updated)
            VALUES (%s, %s, %s, %s, %s, %s, NOW())
            ON CONFLICT (tweet_id_original) DO UPDATE
            SET label_manual = COALESCE(EXCLUDED.label_manual, public.tweets_farmakovigilans.label_manual),
                last_updated = NOW()
        """
        cur.execute(insert_query, (tweet_id, tweet_text, created_at, username, obat_target, label_manual))
        if cur.rowcount > 0:
            inserted += 1

    conn.commit()
    cur.close()
    conn.close()
    print(f"Berhasil ingest {inserted} tweet baru dari CSV.")
    return inserted

# 7. Fungsi Eksekusi Utama (Ambil, Proses, dan Update Database)
def process_and_update(reclassify_with_manual=False):
    # Ambil data
    conn = psycopg2.connect(**DB_CONFIG)
    if reclassify_with_manual:
        query = """
            SELECT id, tweet_text, obat_target
            FROM public.tweets_farmakovigilans
            WHERE label_sistem IS NULL OR label_manual IS NOT NULL;
        """
    else:
        query = "SELECT id, tweet_text, obat_target FROM public.tweets_farmakovigilans WHERE label_sistem IS NULL;"
    df = pd.read_sql_query(query, conn)
    
    if df.empty:
        print("Tidak ada data baru untuk diproses.")
        conn.close()
        return

    cur = conn.cursor()

    # Iterasi dan pembaruan data
    for index, row in df.iterrows():
        id_tweet = row['id']
        teks_asli = row['tweet_text']
        
        teks_bersih = clean_text(teks_asli)
        teks_preprocessed = preprocess_text(teks_bersih)
        label, gejala = classify_tweet(teks_bersih)
        gejala_sql = gejala if len(gejala) > 0 else None
        teks_normalized = normalize_informal_text(teks_bersih)
        temporal_ditemukan = _find_matches(teks_normalized, KAMUS_TEMPORAL)
        temporal_sql = ", ".join(temporal_ditemukan) if temporal_ditemukan else None
        
        update_query = """
            UPDATE public.tweets_farmakovigilans
            SET tweet_text_cleaned = %s,
                tweet_text_preprocessed = %s,
                label_sistem = %s,
                gejala_terdeteksi = %s,
                kata_kunci_temporal = %s,
                is_verified = %s
            WHERE id = %s
        """
        cur.execute(update_query, (teks_bersih, teks_preprocessed, label, gejala_sql, temporal_sql, True, id_tweet))
    
    conn.commit()
    cur.close()
    conn.close()
    print(f"Berhasil memproses dan mengupdate {len(df)} baris data.")


# 8. Orkestrasi end-to-end: koleksi API X -> simpan DB -> klasifikasi rule-based
def collect_and_process():
    if DATA_SOURCE == "csv":
        ingest_csv_to_db(CSV_INPUT_PATH)
        # Saat mode CSV, lakukan re-klasifikasi aman pada data berlabel manual
        process_and_update(reclassify_with_manual=True)
    else:
        tweets = fetch_tweets_from_x(X_QUERY, MAX_TWEETS)
        insert_tweets_to_db(tweets)
        process_and_update()

# Pemicu Eksekusi
if __name__ == "__main__":
    collect_and_process()