import csv
import re
from pathlib import Path

SRC = Path("sample_tweets_manual_synthetic.csv")
BAK = Path("sample_tweets_manual_synthetic.backup.csv")

SYMPTOMS = [
    "mual",
    "muntah",
    "pusing",
    "pening",
    "kliyengan",
    "ruam",
    "gatal",
    "biduran",
    "sesak",
    "berdebar",
    "diare",
    "lemes",
    "ngantuk",
    "pucat",
    "sakit perut",
    "nyeri lambung",
    "perih lambung",
    "iritasi",
    "alergi",
    "bengkak",
]

OPENERS = [
    "barusan",
    "td",
    "baru aja",
    "abis",
    "habis",
    "dr td",
    "mlm ini",
    "pagi ini",
    "siang td",
    "sore ini",
]

ENDINGS = [
    "masih kupantau dulu",
    "smg cuma efek sementara",
    "moga besok udahan",
    "kuliat dulu sambil rebahan",
    "kalo lanjut fix cek dokter",
    "sementara minum anget dulu",
    "kucatet dulu reaksinya",
    "moga gk kenapa2",
]

UNIQUE_SUFFIX = [
    "buat skrg segitu dulu",
    "ntr malem cek lagi kondisinya",
    "aku update lg kalo ada perubahan",
    "sementara kuhandle pelan2 dulu",
    "smg besok udh jauh enakan",
    "ini jadi catetan pribadi dulu",
    "biar aman aku monitor berkala",
    "gas recovery pelan2 dulu",
    "moga cepet stabil lagi",
    "kujaga aktivitas biar gk kebablasan",
    "aku pending dulu aktivitas berat",
    "kondisi skrg masih kucek bertahap",
]

BUY_TEMPLATES = [
    "{op} beli {obat} buat stok rumah, jaga2 kalo butuh",
    "habis restock {obat} di rumah, biar gk panik kalo perlu",
    "aku nambah {obat} buat persediaan keluarga bln ini",
    "stok {obat} di rumah baru kuisi lagi, antisipasi aja",
    "baru ambil {obat} buat kotak obat di rumah",
]

REMIND_TEMPLATES = [
    "reminder: minum {obat} jgn ngasal, ikut dosis ya",
    "jgn lupa {obat} tetep sesuai aturan pakai, jgn telat makan",
    "aku pasang alarm biar minum {obat} on time & sesuai dosis",
    "minum {obat} harus teratur, jgn dobel dosis",
    "catetan dikit: pake {obat} secukupnya sesuai anjuran",
]

GOOD_TEMPLATES = [
    "so far {obat} lumayan ngebantu, badan mendingan",
    "hari ini habis pake {obat}, keluhan utama agak reda",
    "aku pake {obat} dan efeknya lumayan oke buat skrg",
    "{obat} kerasa bantu, walau belum pulih total",
    "sementara {obat} cukup nolong, smg stabil",
]

NEUTRAL_TEMPLATES = [
    "aku pake {obat} kalo perlu aja, lanjut istirahat dulu",
    "buat mlm ini cukup {obat} dulu, terus banyakin tidur",
    "{obat} kupake seperlunya, skrg fokus recovery",
    "aku stop dulu aktivitas, minum {obat} seperlunya",
    "pake {obat} pas butuh aja, sisanya jaga kondisi",
]

def pick(arr, idx):
    return arr[idx % len(arr)]


def find_symptoms(text):
    t = text.lower()
    found = [s for s in SYMPTOMS if s in t]
    if not found:
        return ["nggak enak badan"]
    # unik urutan kemunculan
    uniq = []
    for s in found:
        if s not in uniq:
            uniq.append(s)
    return uniq[:2]


def style_reaction(obat, text, i):
    sym = find_symptoms(text)
    op = pick(OPENERS, i)
    end = pick(ENDINGS, i)
    if len(sym) >= 2:
        return f"{op} minum {obat}, malah kerasa {sym[0]} + {sym[1]}, {end}"
    return f"{op} minum {obat}, badan kerasa {sym[0]}, {end}"


def style_observe(obat, text, i):
    sym = find_symptoms(text)
    return f"habis konsumsi {obat}, ada {sym[0]} ringan, tp masih kupantau" if i % 2 == 0 else f"setelah pake {obat}, sempet {sym[0]} dikit, sementara observasi dulu"


def style_good_with_minor(obat, text, i):
    sym = find_symptoms(text)
    return f"{obat} bantu bgt sih, cuma sempet {sym[0]} tipis td malem" if i % 2 == 0 else f"overall {obat} cocok, tp td sempet {sym[0]} ringan"


def rewrite_text(row, i):
    text = (row["tweet_text"] or "").strip()
    obat = row["obat_target"].strip().lower()
    low = text.lower()

    if "baru beli" in low or "stok" in low or "persediaan" in low:
        return pick(BUY_TEMPLATES, i).format(obat=obat, op=pick(OPENERS, i))
    if "ingat minum" in low or "sesuai dosis" in low:
        return pick(REMIND_TEMPLATES, i).format(obat=obat)
    if "lumayan membantu" in low or "membaik" in low or "cukup baik" in low:
        if any(k in low for k in ["meski", "tapi", "namun", "walau", "meskipun"]):
            return style_good_with_minor(obat, low, i)
        return pick(GOOD_TEMPLATES, i).format(obat=obat)
    if "saat perlu" in low or "istirahat" in low:
        return pick(NEUTRAL_TEMPLATES, i).format(obat=obat)
    if "sementara tetap observasi" in low or "masih dipantau" in low or "faktor lain" in low:
        return style_observe(obat, low, i)

    # default: keluhan/reaksi
    return style_reaction(obat, low, i)


def context_key(text: str) -> str:
    t = text.lower().strip()
    t = re.sub(r"(parasetamol|paracetamol|ibuprofen|ctm|chlorpheniramine|proris|pct)", "{obat}", t)
    t = re.sub(r"\s+", " ", t)
    return t


def main():
    if not SRC.exists():
        raise SystemExit(f"File tidak ditemukan: {SRC}")

    BAK.write_bytes(SRC.read_bytes())

    with SRC.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
        fieldnames = rows[0].keys() if rows else []

    seen_exact = set()
    seen_context = set()
    for i, row in enumerate(rows):
        new_text = rewrite_text(row, i)

        # pastikan tidak exact duplicate
        if new_text.lower() in seen_exact:
            new_text = f"{new_text}, {pick(UNIQUE_SUFFIX, i)}"

        # pastikan tidak context duplicate (setelah normalisasi nama obat)
        key = context_key(new_text)
        if key in seen_context:
            new_text = f"{new_text}, {pick(UNIQUE_SUFFIX, i + 3)}"
            key = context_key(new_text)

        # fallback terakhir bila masih bentrok
        if new_text.lower() in seen_exact or key in seen_context:
            new_text = f"{new_text}, catatan hari ke-{(i % 27) + 1}"
            key = context_key(new_text)

        seen_exact.add(new_text.lower())
        seen_context.add(key)
        row["tweet_text"] = new_text

    with SRC.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"OK. Backup: {BAK}. Total rows: {len(rows)}")


if __name__ == "__main__":
    main()
