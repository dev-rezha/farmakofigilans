import csv
import datetime as dt
import re
from calendar import monthrange

try:
    import yt_dlp
except Exception:
    yt_dlp = None


QUERIES = [
    "efek samping ibuprofen",
    "habis minum paracetamol mual",
    "ctm bikin ngantuk",
    "proris efek samping",
    "chlorpheniramine bikin ngantuk",
    "parasetamol pusing",
    "pct mual",
]

ID_HINT_WORDS = {
    "yang", "dan", "dengan", "untuk", "saya", "aku", "kami", "kamu", "ini", "itu",
    "obat", "minum", "efek", "samping", "mual", "pusing", "ngantuk", "gatal", "ruam",
    "setelah", "habis", "langsung", "bikin", "jadi", "banget", "perut", "lambung",
}


def is_likely_indonesian(text: str) -> bool:
    low = (text or "").lower()
    tokens = re.findall(r"[a-zA-Z]+", low)
    if not tokens:
        return False
    hits = sum(1 for t in tokens if t in ID_HINT_WORDS)
    return hits >= 2


def map_obat(text: str) -> str:
    t = (text or "").lower()
    if any(k in t for k in ["paracetamol", "parasetamol", "acetaminophen", "pct"]):
        return "parasetamol"
    if any(k in t for k in ["ibuprofen", "proris"]):
        return "ibuprofen"
    if any(k in t for k in ["chlorpheniramine", "ctm"]):
        return "ctm"
    return ""


def ymd(s: str) -> str:
    if not s or len(s) != 8:
        return dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    return f"{s[:4]}-{s[4:6]}-{s[6:8]} 00:00:00"


def fetch_month_items(year: int, month: int, target: int = 50):
    if yt_dlp is None:
        raise RuntimeError("Dependensi yt_dlp belum ada. Install dulu: pip install yt-dlp")

    first = dt.date(year, month, 1)
    last = dt.date(year, month, monthrange(year, month)[1])
    rows = []
    seen = set()
    filtered_non_target = 0

    ydl_search_opts = {
        "quiet": True,
        "extract_flat": True,
        "skip_download": True,
        "noplaylist": True,
    }
    ydl_video_opts = {
        "quiet": True,
        "skip_download": True,
        "getcomments": True,
    }

    for q in QUERIES:
        query = f"ytsearch20:{q} after:{first.isoformat()} before:{last.isoformat()}"
        try:
            with yt_dlp.YoutubeDL(ydl_search_opts) as ydl:
                info = ydl.extract_info(query, download=False)
            entries = info.get("entries", []) if isinstance(info, dict) else []
        except Exception:
            entries = []

        for e in entries:
            vid = e.get("id")
            if not vid:
                continue

            try:
                with yt_dlp.YoutubeDL(ydl_video_opts) as ydl:
                    v = ydl.extract_info(f"https://www.youtube.com/watch?v={vid}", download=False)
            except Exception:
                continue

            comments = v.get("comments") or []
            created_at = ymd(v.get("upload_date"))
            channel = v.get("channel_id") or v.get("uploader_id") or "youtube_user"

            for c in comments:
                text = (c.get("text") or "").strip().replace("\n", " ")
                if not text:
                    continue
                if not is_likely_indonesian(text):
                    continue

                obat = map_obat(text)
                if not obat:
                    filtered_non_target += 1
                    continue

                key = f"yt_{vid}_{hash(text)}"
                if key in seen:
                    continue
                seen.add(key)

                rows.append(
                    {
                        "tweet_id_original": key,
                        "tweet_text": text,
                        "created_at": created_at,
                        "username": f"yt_{channel}",
                        "obat_target": obat,
                    }
                )

                if len(rows) >= target:
                    print(
                        f"AUDIT {year}-{month:02d}: kept={len(rows)} filtered_non_target={filtered_non_target}"
                    )
                    return rows

    print(f"AUDIT {year}-{month:02d}: kept={len(rows)} filtered_non_target={filtered_non_target}")
    return rows


def main():
    all_rows = []
    for m in range(1, 13):
        month_rows = fetch_month_items(2025, m, target=50)
        all_rows.extend(month_rows)
        print(f"MONTH_{m:02d}", len(month_rows))

    with open("sample_tweets_manual.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["tweet_id_original", "tweet_text", "created_at", "username", "obat_target"],
        )
        w.writeheader()
        w.writerows(all_rows)

    print("WROTE_ROWS", len(all_rows))


if __name__ == "__main__":
    main()
