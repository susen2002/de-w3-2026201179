import csv
import random
import sys
from datetime import date, timedelta

DOMAINS = [
    ("kitabxana", ["Mərkəzi Filial", "Nəsimi Filialı", "Yasamal Filialı"]),
    ("kinoteatr", ["28 Mall Filialı", "Gənclik Filialı", "Dəniz Mall Filialı"]),
    ("fitnes_klub", ["Elmlər Filialı", "Xətai Filialı", "Bayıl Filialı"]),
    ("onlayn_kurs", ["Data Track", "SQL Track", "Python Track"]),
]

NAMES = [
    "Aysel Məmmədova", "Elvin Əliyev", "Nigar Həsənova", "Rauf Quliyev",
    "Leyla Kərimova", "Murad Hüseynov", "Səbinə Cəfərova", "Tural İsmayılov",
    "Zəhra Abdullayeva", "Kamran Babayev", "Fidan Rzayeva", "Orxan Zeynalov",
]

ITEMS = [
    ("ITM-01", "Əsas paket", 25.0),
    ("ITM-02", "Standart paket", 45.0),
    ("ITM-03", "Pro paket", 80.0),
    ("ITM-04", "Aylıq abunə", 60.0),
    ("ITM-05", "İllik abunə", 450.0),
    ("ITM-06", "Əlavə sessiya", 15.0),
    ("ITM-07", "Arxivləşdirilmiş xidmət", 30.0),
    ("ITM-08", "Promo kupon", 10.0),
]

def main():
    if len(sys.argv) < 2:
        print("Istifade: py -3 gen_w3.py <ID>")
        sys.exit(1)

    sid = int(sys.argv[1])
    rng = random.Random(sid)

    domain, branches = DOMAINS[sid % len(DOMAINS)]
    n_people = 250 + (sid % 100)
    n_events = 3000 + (sid % 1500)

    print(f"ID: {sid} | Domen: {domain} | Filiallar: {', '.join(branches)}")

    with open("people.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["person_id", "full_name", "branch", "city", "segment"])
        people_rows = []
        for pid in range(1, n_people + 1):
            name = f"{rng.choice(NAMES)} #{pid}"
            branch = rng.choice(branches)
            city = branch.split()[0]
            segment = rng.choice(["Standard", "VIP", "Student"])
            row = [pid, name, branch, city, segment]
            people_rows.append(row)
            w.writerow(row)

    with open("items.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "item_name", "category", "base_price"])
        for code, name, price in ITEMS:
            w.writerow([code, name, domain, price])

    start_dt = date(2026, 1, 1)
    active_items = [x for x in ITEMS if x[0] != "ITM-07"]

    with open("events.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["event_id", "person_id", "item_id", "branch", "event_date", "quantity", "amount"])
        for eid in range(1, n_events + 1):
            pid = rng.randint(1, n_people)
            code, _, price = rng.choice(active_items)
            branch = people_rows[pid - 1][2]
            ev_date = start_dt + timedelta(days=rng.randint(0, 300))
            qty = rng.randint(1, 3)
            amt = round(price * qty * rng.uniform(0.9, 1.15), 2)
            w.writerow([eid, pid, code, branch, ev_date.isoformat(), qty, amt])

    change_dates = ["2026-03-01", "2026-06-01", "2026-09-01"]
    hot_person = (sid % n_people) + 1

    with open("changes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["change_id", "person_id", "effective_date", "new_branch", "new_city", "new_segment"])
        cid = 1
        for d in change_dates:
            new_branch = rng.choice(branches)
            w.writerow([cid, hot_person, d, new_branch, new_branch.split()[0], "VIP"])
            cid += 1
        for _ in range(25):
            pid = rng.randint(1, n_people)
            new_branch = rng.choice(branches)
            w.writerow([cid, pid, rng.choice(change_dates), new_branch, new_branch.split()[0], rng.choice(["Standard", "VIP", "Student"])])
            cid += 1

    print("Yaradildi: people.csv, items.csv, events.csv, changes.csv")

if __name__ == "__main__":
    main()
