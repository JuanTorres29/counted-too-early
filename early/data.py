"""Two public records, reduced to dates.

    python -m early.data aiid   FOLDER 2026-12-21 BACKUPS    an unpacked weekly backup of the AI Incident Database,
                                                             its date, and a folder with older ones as they come
    python -m early.data courts FOLDER                       dated copies of the court list, YYYYMMDDhhmmss.csv

Nothing else is kept: no names, no titles, no text. The first one needs `pip install pymongo`.
"""
import csv
import datetime as dt
import re
import sys
import tarfile
from collections import Counter
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / "data"

# On this day the database moved, and the records it already had were stamped again.
MOVED = dt.date(2022, 4, 13)


def day(text):
    """An ISO date as a day number, or None."""
    try:
        return dt.date.fromisoformat((text or "")[:10]).toordinal()
    except ValueError:
        return None


def iso(number):
    return dt.date.fromordinal(int(number)).isoformat()


def created(record_id):
    """The day a record was created: its identifier holds the second."""
    stamp = int(re.search(r"[0-9a-f]{24}", str(record_id)).group()[:8], 16)
    return dt.datetime.fromtimestamp(stamp, dt.timezone.utc).date()


def build_aiid(folder, read_on, backups):
    """When each incident happened and when it got into the database."""
    copies = older_backups(backups)
    before = [records for day_of_it, records in copies.items() if day_of_it < MOVED.toordinal()][-1]
    csv.field_size_limit(10**9)
    rows, skipped = [], 0
    with open(Path(folder) / "incidents.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            happened, entered, how = day(r["date"]), created(r["_id"]), "record"
            if entered <= MOVED:
                # the last backup before the move still has the identifiers it had then
                entered, how = before[int(r["incident_id"])][1], "record before the move"
            if happened is None:
                skipped += 1
                continue
            rows.append((int(r["incident_id"]), iso(happened), entered.isoformat(), how))
    rows.sort()
    write("aiid.csv", ("incident", "happened", "entered", "entered_from"), rows)
    write("aiid_read_on.csv", ("read_on",), [(read_on,)])
    print(f"{len(rows)} incidents, {skipped} without a date")

    shown, seen, last = [], {}, ""
    for read_day, records in copies.items():
        years = Counter(dt.date.fromordinal(d).year for d, _ in records.values() if d)
        shown += [(iso(read_day), y, years[y]) for y in sorted(years) if y >= 2012]
        for number in records.keys() - seen.keys():
            seen[number] = (last, iso(read_day))
        last = iso(read_day)
    write("aiid_backups.csv", ("read_on", "year", "incidents"), shown)
    write("aiid_first_seen.csv", ("incident", "not_yet_on", "there_on"), [(n, *seen[n]) for n in sorted(seen)])
    print(f"{len(copies)} older backups, from {iso(min(copies))} to {iso(max(copies))}")


def older_backups(folder):
    """{day of the backup: {incident: (day it happened, date its record was created)}}"""
    import bson
    copies = {}
    for path in sorted(Path(folder).glob("backup-*.tar.bz2")):
        read_on = dt.date(*map(int, re.match(r"backup-(\d{4})(\d\d)(\d\d)", path.name).groups())).toordinal()
        with tarfile.open(path) as tar:
            name = next(n for n in tar.getnames() if n.endswith("/incidents.bson"))
            lines = bson.decode_all(tar.extractfile(name).read())
        records = {}
        for r in lines:
            # before the move there was a line for each report: the first one opened the incident
            here = (day(str(r.get("date") or r.get("incident_date"))), created(r["_id"]))
            there = records.get(r["incident_id"], here)
            records[r["incident_id"]] = min(here, there, key=lambda x: x[1])
        copies[read_on] = records
    return copies


def build_courts(folder):
    """How many cases of each decision date were on the list, copy by copy."""
    copies = {}
    for path in sorted(Path(folder).glob("*.csv")):
        if not path.stat().st_size:
            continue
        read_on = dt.date(int(path.name[:4]), int(path.name[4:6]), int(path.name[6:8])).toordinal()
        with open(path, encoding="utf-8-sig", newline="") as f:
            decided = Counter(day(r["Date"]) for r in csv.DictReader(f))
        decided.pop(None, None)
        copies[read_on] = {d: n for d, n in decided.items() if d <= read_on}
    rows = [(iso(t), iso(d), n) for t in sorted(copies) for d, n in sorted(copies[t].items())]
    write("courts.csv", ("read_on", "decided_on", "cases"), rows)
    print(f"{len(copies)} copies, {sum(copies[max(copies)].values())} cases in the last one")


def write(name, header, rows, folder=DATA):
    with open(Path(folder) / name, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def read(name, folder=DATA):
    with open(Path(folder) / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Record:
    """Events, and when each one got on record."""

    def __init__(self, happened, entered, weight=None, last=None):
        self.happened = np.asarray(happened, dtype=int)
        self.entered = np.asarray(entered, dtype=int)
        self.weight = np.ones(len(self.happened)) if weight is None else np.asarray(weight, float)
        self.last = int(self.entered.max()) if last is None else last

    def count(self, first, after, today):
        """Events from day `first` until the day before `after`, as the record stood on `today`."""
        keep = (self.happened >= first) & (self.happened < after) & (self.entered <= today)
        return float(self.weight[keep].sum())


def aiid():
    """The AI Incident Database, as of the day of the weekly backup."""
    rows = read("aiid.csv")
    return Record([day(r["happened"]) for r in rows], [day(r["entered"]) for r in rows],
                  last=day(read("aiid_read_on.csv")[0]["read_on"]))


def court_copies():
    """The court list, copy by copy: {day of the copy: {day of the decision: cases}}."""
    copies = {}
    for r in read("courts.csv"):
        copies.setdefault(day(r["read_on"]), {})[day(r["decided_on"])] = int(r["cases"])
    return dict(sorted(copies.items()))


if __name__ == "__main__":
    {"aiid": build_aiid, "courts": build_courts}[sys.argv[1]](*sys.argv[2:])
