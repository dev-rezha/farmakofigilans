import csv
import datetime
import random
import requests

URL = "https://api.fda.gov/drug/event.json?limit=50"


def pick_obat(meds):
    meds_l = [(m or "").lower() for m in meds]
    if any(("paracetamol" in m) or ("acetaminophen" in m) for m in meds_l):
        return "parasetamol"
    if any("ibuprofen" in m for m in meds_l):
        return "ibuprofen"
    if any(("chlorpheniramine" in m) or (m == "ctm") for m in meds_l):
        return "ctm"
    return random.choice(["parasetamol", "ibuprofen", "ctm"])


def to_created_at(receipt_date):
    raw = str(receipt_date or "")
    if len(raw) == 8 and raw.isdigit():
        return f"{raw[0:4]}-{raw[4:6]}-{raw[6:8]} 12:00:00"
    return datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def main():
    resp = requests.get(URL, timeout=60)
    resp.raise_for_status()
    data = resp.json().get("results", [])

    rows = []
    for i, ev in enumerate(data, start=1):
        rid = str(ev.get("safetyreportid", f"event_{i}"))
        patient = ev.get("patient") or {}
        drugs = patient.get("drug") or []
        reactions = patient.get("reaction") or []

        med_names = []
        for d in drugs:
            m = (d.get("medicinalproduct") or "").strip()
            if m:
                med_names.append(m)

        react_terms = []
        for r in reactions:
            t = (r.get("reactionmeddrapt") or "").strip()
            if t:
                react_terms.append(t)

        med_txt = ", ".join(med_names[:3]) if med_names else "obat"
        react_txt = ", ".join(react_terms[:4]) if react_terms else "gejala tidak dispesifikkan"

        text = f"Laporan efek samping setelah penggunaan {med_txt}: {react_txt}."
        created_at = to_created_at(ev.get("receiptdate"))
        username = "openfda_public"
        obat_target = pick_obat(med_names)

        rows.append([f"openfda_{rid}", text, created_at, username, obat_target])

    with open("sample_tweets_manual.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tweet_id_original", "tweet_text", "created_at", "username", "obat_target"])
        w.writerows(rows[:50])

    print("WROTE_ROWS", min(len(rows), 50))


if __name__ == "__main__":
    main()
