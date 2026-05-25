import csv
import datetime
import requests
import urllib3
import re
from urllib.parse import quote_plus
from calendar import monthrange
import hashlib

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; FarmakoBot/1.0)"}

# Query difokuskan ke pengalaman efek samping
QUERIES = [
    "ibuprofen side effects",
    "paracetamol side effects",
    "acetaminophen nausea dizziness",
    "chlorpheniramine drowsy",
    "ctm ngantuk",
]

# Indikator sederhana bahasa Indonesia (rule-based ringan, tanpa dependency tambahan)
ID_HINT_WORDS = {
    "yang", "dan", "dengan", "untuk", "saya", "aku", "kami", "kamu", "dia",
    "ini", "itu", "dari", "pada", "karena", "setelah", "sebelum", "jadi", "banget",
    "obat", "minum", "efek", "samping", "mual", "pusing", "ngantuk", "gatal",
    "ruam", "perut", "lambung", "sakit", "bikin", "habis", "langsung", "kayak"
}


def translate_to_id(text: str) -> str:
    """Translate text to Indonesian using free Google endpoint (no credential)."""
    raw = (text or "").strip()
    if not raw:
        return ""
    try:
        url = "https://translate.googleapis.com/translate_a/single"
        params = {
            "client": "gtx",
            "sl": "auto",
            "tl": "id",
            "dt": "t",
            "q": raw,
        }
        r = requests.get(url, params=params, timeout=25, verify=False)
        if r.status_code != 200:
            return raw
        data = r.json()
        # format: [[['hasil', 'source', ...], ...], ...]
        parts = data[0] if isinstance(data, list) and data else []
        translated = "".join(p[0] for p in parts if isinstance(p, list) and p)
        return translated.strip() or raw
    except Exception:
        return raw


def map_obat(text: str) -> str:
    t = (text or "").lower()
    if any(k in t for k in ["paracetamol", "acetaminophen", "parasetamol", "pct"]):
        return "parasetamol"
    if any(k in t for k in ["ibuprofen", "proris"]):
        return "ibuprofen"
    if any(k in t for k in ["chlorpheniramine", "ctm"]):
        return "ctm"
    return ""


def is_likely_indonesian(text: str) -> bool:
    """Deteksi ringan bahasa Indonesia berbasis kemunculan kata umum ID."""
    low = (text or "").lower()
    tokens = re.findall(r"[a-zA-Z]+", low)
    if not tokens:
        return False

    # minimal 2 kata indikator agar lebih ketat dan kurangi false-positive
    hits = sum(1 for t in tokens if t in ID_HINT_WORDS)
    return hits >= 2


def unix_to_str(ts):
    try:
        return datetime.datetime.utcfromtimestamp(float(ts)).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def fetch_items(limit_each=25):
    items = []
    seen = set()
    for q in QUERIES:
        # Mirror API publik untuk data Reddit tanpa credential
        # Docs umum: /reddit/search/submission/?q=<query>&size=<n>
        url = f"https://api.pullpush.io/reddit/search/submission/?q={quote_plus(q)}&size={limit_each}&sort=desc&sort_type=created_utc"
        r = requests.get(url, headers=HEADERS, timeout=30, verify=False)
        if r.status_code != 200:
            continue
        payload = r.json()
        data = payload.get("data", []) if isinstance(payload, dict) else []
        for d in data:
            pid = d.get("id")
            if not pid or pid in seen:
                continue
            seen.add(pid)
            title = (d.get("title") or "").strip()
            body = (d.get("selftext") or "").strip()
            text = f"{title}. {body}".strip().replace("\n", " ")
            if not text:
                continue
            # Filter relevansi ESO sederhana
            low = text.lower()
            if not any(k in low for k in ["side effect", "nausea", "dizzy", "vomit", "rash", "gatal", "pusing", "mual", "ngantuk", "drowsy"]):
                continue
            if not is_likely_indonesian(text):
                continue
            text_id = translate_to_id(text)
            items.append(
                {
                    "id": f"reddit_{pid}",
                    "text": text_id,
                    "created_at": unix_to_str(d.get("created_utc")),
                    "username": f"reddit_{(d.get('author') or 'user')}",
                    "obat_target": map_obat(text_id),
                }
            )
    return items


def to_unix(dt: datetime.datetime) -> int:
    return int(dt.replace(tzinfo=datetime.timezone.utc).timestamp())


def make_twitter_like_id(source_id: str, created_at: str) -> str:
    """Generate numeric 19-digit ID (twitter-like snowflake style)."""
    try:
        dt = datetime.datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
        ts_ms = int(dt.replace(tzinfo=datetime.timezone.utc).timestamp() * 1000)
    except Exception:
        ts_ms = int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000)
    base = max(10**18, ts_ms * 1000)
    h = int(hashlib.sha1(str(source_id).encode("utf-8")).hexdigest()[:6], 16) % 1000
    return str(base + h)


def fetch_month_items(year: int, month: int, target: int = 50):
    start = datetime.datetime(year, month, 1)
    end = datetime.datetime(year, month, monthrange(year, month)[1], 23, 59, 59)
    after_ts = to_unix(start)
    before_ts = to_unix(end)

    collected = []
    seen = set()

    for q in QUERIES:
        cursor_before = before_ts
        retries = 0
        while len(collected) < target and retries < 6:
            url = (
                "https://api.pullpush.io/reddit/search/submission/"
                f"?q={quote_plus(q)}&size=100&sort=desc&sort_type=created_utc"
                f"&after={after_ts}&before={cursor_before}"
            )
            r = requests.get(url, headers=HEADERS, timeout=30, verify=False)
            if r.status_code != 200:
                break
            payload = r.json()
            data = payload.get("data", []) if isinstance(payload, dict) else []
            if not data:
                break

            min_ts = cursor_before
            for d in data:
                pid = d.get("id")
                if not pid or pid in seen:
                    continue
                seen.add(pid)
                title = (d.get("title") or "").strip()
                body = (d.get("selftext") or "").strip()
                text = f"{title}. {body}".strip().replace("\n", " ")
                if not text:
                    continue
                low = text.lower()
                if not any(k in low for k in ["side effect", "nausea", "dizzy", "vomit", "rash", "gatal", "pusing", "mual", "ngantuk", "drowsy"]):
                    continue
                if not is_likely_indonesian(text):
                    continue

                created_at = unix_to_str(d.get("created_utc"))
                text_id = translate_to_id(text)
                tw_id = make_twitter_like_id(pid, created_at)
                collected.append(
                    {
                        "id": tw_id,
                        "text": text_id,
                        "created_at": created_at,
                        "username": f"reddit_{(d.get('author') or 'user')}",
                        "obat_target": map_obat(text_id),
                    }
                )
                if len(collected) >= target:
                    break

                ts = d.get("created_utc")
                try:
                    ts = int(float(ts))
                    if ts < min_ts:
                        min_ts = ts
                except Exception:
                    pass

            if len(collected) >= target:
                break

            if min_ts >= cursor_before:
                break
            cursor_before = max(after_ts, min_ts - 1)
            retries += 1

        if len(collected) >= target:
            break

    return collected[:target]


def main():
    rows = []
    for m in range(1, 13):
        month_rows = fetch_month_items(2025, m, target=50)
        rows.extend(month_rows)
        print(f"MONTH_{m:02d}", len(month_rows))

    with open("sample_tweets_manual.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tweet_id_original", "tweet_text", "created_at", "username", "obat_target"])
        for r in rows:
            w.writerow([r["id"], r["text"], r["created_at"], r["username"], r["obat_target"]])

    print("WROTE_ROWS", len(rows))


if __name__ == "__main__":
    main()
