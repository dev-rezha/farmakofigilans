import csv
import re
from pathlib import Path


CSV_PATH = Path("sample_tweets_manual.csv")


REPLS = [
    (r"\bI am\b", "aku"),
    (r"\bI'm\b", "aku"),
    (r"\bI have\b", "aku punya"),
    (r"\bI had\b", "aku sempet"),
    (r"\bI feel\b", "aku ngerasa"),
    (r"\bI was\b", "aku"),
    (r"\bI\b", "aku"),
    (r"\bmy\b", "aku"),
    (r"\bme\b", "aku"),
    (r"\bmine\b", "punyaku"),
    (r"\byou\b", "kamu"),
    (r"\byour\b", "kamu"),
    (r"\bdoctor\b", "dokter"),
    (r"\bhospital\b", "rumah sakit"),
    (r"\bmedicine\b", "obat"),
    (r"\bmedication\b", "obat"),
    (r"\bpainkiller\b", "obat nyeri"),
    (r"\bpain\b", "nyeri"),
    (r"\bside effects?\b", "efek samping"),
    (r"\bside effect\b", "efek samping"),
    (r"\bside effects\b", "efek samping"),
    (r"\bsurgery\b", "operasi"),
    (r"\bafter\b", "setelah"),
    (r"\bbefore\b", "sebelum"),
    (r"\bwith\b", "dengan"),
    (r"\bwithout\b", "tanpa"),
    (r"\band\b", "dan"),
    (r"\bbut\b", "tapi"),
    (r"\bbecause\b", "karena"),
    (r"\bfor\b", "buat"),
    (r"\bto\b", "ke"),
    (r"\bfrom\b", "dari"),
    (r"\bvery\b", "banget"),
    (r"\breally\b", "bener-bener"),
    (r"\bnot\b", "nggak"),
    (r"\bno\b", "nggak ada"),
    (r"\byes\b", "iya"),
    (r"\bheadache\b", "sakit kepala"),
    (r"\bnausea\b", "mual"),
    (r"\bdizzy\b", "pusing"),
    (r"\bfever\b", "demam"),
    (r"\bcough\b", "batuk"),
    (r"\bcold\b", "flu"),
    (r"\bthroat\b", "tenggorokan"),
    (r"\bstomach\b", "lambung"),
    (r"\bheartburn\b", "asam lambung"),
    (r"\ballergy\b", "alergi"),
    (r"\brash\b", "ruam"),
    (r"\bbetter\b", "mendingan"),
    (r"\bworse\b", "makin parah"),
    (r"\btired\b", "capek"),
    (r"\bsleepy\b", "ngantuk"),
    (r"\bweak\b", "lemes"),
    (r"\bthanks\b", "makasih"),
    (r"\bthank you\b", "makasih"),
    (r"\bplease\b", "tolong"),
    (r"\bthe\b", "itu"),
    (r"\ba\b", "sebuah"),
    (r"\ban\b", "sebuah"),
    (r"\bthis\b", "ini"),
    (r"\bthat\b", "itu"),
    (r"\bthese\b", "ini"),
    (r"\bthose\b", "itu"),
    (r"\bwhat\b", "apa"),
    (r"\bwhen\b", "kapan"),
    (r"\bwhere\b", "di mana"),
    (r"\bwhy\b", "kenapa"),
    (r"\bhow\b", "gimana"),
    (r"\bwho\b", "siapa"),
    (r"\bwhich\b", "yang"),
    (r"\bif\b", "kalau"),
    (r"\bthen\b", "lalu"),
    (r"\bthan\b", "daripada"),
    (r"\binto\b", "ke dalam"),
    (r"\bonto\b", "ke atas"),
    (r"\bover\b", "di atas"),
    (r"\bunder\b", "di bawah"),
    (r"\bagain\b", "lagi"),
    (r"\balways\b", "selalu"),
    (r"\bnever\b", "nggak pernah"),
    (r"\bsometimes\b", "kadang"),
    (r"\boften\b", "sering"),
    (r"\busually\b", "biasanya"),
    (r"\bmaybe\b", "mungkin"),
    (r"\bprobably\b", "kemungkinan"),
    (r"\bjust\b", "aja"),
    (r"\bonly\b", "cuma"),
    (r"\beven\b", "bahkan"),
    (r"\bstill\b", "masih"),
    (r"\bany\b", "apa pun"),
    (r"\bmore\b", "lebih"),
    (r"\bless\b", "lebih sedikit"),
    (r"\bmost\b", "paling"),
    (r"\bmany\b", "banyak"),
    (r"\bfew\b", "sedikit"),
    (r"\bfirst\b", "pertama"),
    (r"\bsecond\b", "kedua"),
    (r"\bthird\b", "ketiga"),
    (r"\bweek\b", "minggu"),
    (r"\bday\b", "hari"),
    (r"\bmonth\b", "bulan"),
    (r"\byear\b", "tahun"),
    (r"\btoday\b", "hari ini"),
    (r"\byesterday\b", "kemarin"),
    (r"\btomorrow\b", "besok"),
    (r"\bpost\-op\b", "pasca operasi"),
    (r"\bop\b", "operasi"),
    (r"\bthread\b", "thread"),
]


def tr(text: str) -> str:
    s = text
    for a, b in REPLS:
        s = re.sub(a, b, s, flags=re.IGNORECASE)
    s = (
        s.replace(" tidak ", " nggak ")
        .replace(" saya ", " aku ")
        .replace(" sudah ", " udah ")
        .replace(" saja ", " aja ")
        .replace(" sekali ", " banget ")
    )
    s = re.sub(r"\baku merasa\b", "aku ngerasa", s, flags=re.IGNORECASE)
    s = re.sub(r"\baku mengalami\b", "aku ngalamin", s, flags=re.IGNORECASE)
    s = re.sub(r"\baku menggunakan\b", "aku pake", s, flags=re.IGNORECASE)
    s = re.sub(r"\bcan't\b", "nggak bisa", s, flags=re.IGNORECASE)
    s = re.sub(r"\bdon't\b", "nggak", s, flags=re.IGNORECASE)
    s = re.sub(r"\bdoesn't\b", "nggak", s, flags=re.IGNORECASE)
    s = re.sub(r"\bdidn't\b", "nggak", s, flags=re.IGNORECASE)
    s = re.sub(r"\bwon't\b", "nggak akan", s, flags=re.IGNORECASE)
    s = re.sub(r"\bwouldn't\b", "nggak akan", s, flags=re.IGNORECASE)
    s = re.sub(r"\bshouldn't\b", "seharusnya nggak", s, flags=re.IGNORECASE)
    s = re.sub(r"\bcouldn't\b", "nggak bisa", s, flags=re.IGNORECASE)
    s = re.sub(r"\bit's\b", "itu", s, flags=re.IGNORECASE)
    s = re.sub(r"\bthat's\b", "itu", s, flags=re.IGNORECASE)
    s = re.sub(r"\bthere's\b", "ada", s, flags=re.IGNORECASE)
    s = re.sub(r"\bthere are\b", "ada", s, flags=re.IGNORECASE)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def main() -> None:
    rows = list(csv.DictReader(CSV_PATH.open(encoding="utf-8", newline="")))
    pat = re.compile(
        r"\b(the|and|with|for|I\'m|I\s|my|you|pain|doctor|surgery|hospital|medicine|side effect)\b",
        re.IGNORECASE,
    )

    before = sum(1 for r in rows if pat.search(r["tweet_text"]))
    changed = 0

    for r in rows:
        old = r["tweet_text"]
        new = tr(old)
        if new != old:
            changed += 1
            r["tweet_text"] = new

    after = sum(1 for r in rows if pat.search(r["tweet_text"]))

    with CSV_PATH.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

    print("rows", len(rows))
    print("changed_rows", changed)
    print("likely_english_before", before)
    print("likely_english_after", after)
    print("done")


if __name__ == "__main__":
    main()
