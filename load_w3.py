import csv
from datetime import date, timedelta
from pathlib import Path
import duckdb

DB_PATH = 'warehouse.duckdb'
SCHEMA_PATH = 'schema.sql'

def parse_date(s: str) -> date:
    return date.fromisoformat(s.strip())

def main():
    con = duckdb.connect(DB_PATH)
    con.execute(Path(SCHEMA_PATH).read_text(encoding='utf-8'))
    con.execute('DELETE FROM fact_events;')
    con.execute('DELETE FROM dim_person;')
    con.execute('DELETE FROM dim_item;')
    con.execute('DELETE FROM dim_date;')
    with open('items.csv', newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            con.execute('INSERT INTO dim_item VALUES (?, ?, ?, ?)', [r['item_id'], r['item_name'], r['category'], float(r['base_price'])])
    people = {}
    with open('people.csv', newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            pid = int(r['person_id'])
            people[pid] = {'full_name': r['full_name'], 'branch': r['branch'], 'city': r['city'], 'segment': r['segment'], 'changes': []}
    with open('changes.csv', newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            pid = int(r['person_id'])
            if pid in people:
                people[pid]['changes'].append((parse_date(r['effective_date']), r['new_branch'], r['new_city'], r['new_segment']))
    person_key = 1
    person_versions = {}
    far_future = date(9999, 12, 31)
    for pid, info in sorted(people.items()):
        changes = sorted(info['changes'], key=lambda x: x[0])
        versions = []
        cur_branch, cur_city, cur_segment = info['branch'], info['city'], info['segment']
        cur_from = date(2026, 1, 1)
        for eff_date, n_branch, n_city, n_segment in changes:
            if eff_date <= cur_from:
                cur_branch, cur_city, cur_segment = n_branch, n_city, n_segment
                continue
            valid_to = eff_date - timedelta(days=1)
            con.execute('INSERT INTO dim_person VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', [person_key, pid, info['full_name'], cur_branch, cur_city, cur_segment, cur_from, valid_to, False])
            versions.append((cur_from, valid_to, person_key))
            person_key += 1
            cur_from = eff_date
            cur_branch, cur_city, cur_segment = n_branch, n_city, n_segment
        con.execute('INSERT INTO dim_person VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', [person_key, pid, info['full_name'], cur_branch, cur_city, cur_segment, cur_from, far_future, True])
        versions.append((cur_from, far_future, person_key))
        person_versions[pid] = versions
        person_key += 1
    events, dates_set = [], set()
    with open('events.csv', newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            ev_date = parse_date(r['event_date'])
            dates_set.add(ev_date)
            events.append((int(r['event_id']), int(r['person_id']), r['item_id'], r['branch'], ev_date, int(r['quantity']), float(r['amount'])))
    for d in sorted(dates_set):
        con.execute('INSERT INTO dim_date VALUES (?, ?, ?, ?, ?, ?)', [int(d.strftime('%Y%m%d')), d, d.year, (d.month - 1) // 3 + 1, d.month, d.day])
    for eid, pid, item_id, branch, ev_date, qty, amt in events:
        date_key = int(ev_date.strftime('%Y%m%d'))
        pkey = next((k for vf, vt, k in person_versions[pid] if vf <= ev_date <= vt), person_versions[pid][-1][2])
        con.execute('INSERT INTO fact_events VALUES (?, ?, ?, ?, ?, ?, ?, ?)', [eid, date_key, pkey, item_id, branch, ev_date, qty, amt])
    for tbl in ['dim_date', 'dim_person', 'dim_item', 'fact_events']:
        print(tbl, con.execute(f'SELECT COUNT(*) FROM {tbl}').fetchone()[0])
    con.close()

if __name__ == '__main__':
    main()
