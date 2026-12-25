"""Two public records, reduced to dates.

    python -m early.data aiid   FOLDER 2026-12-21    an unpacked weekly backup of the AI Incident Database, and its date
    python -m early.data copies FOLDER               older weekly backups as they come, backup-YYYYMMDDhhmmss.tar.bz2
    python -m early.data courts FOLDER               dated copies of the court list, named YYYYMMDDhhmmss.csv

Nothing else is kept: no names, no titles, no text.
"""
import ast
import csv
import datetime as dt
import io
import re
import sys
import tarfile
from collections import Counter
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / "data"

# On this day the database moved, and the 172 records it already had were stamped again.
MOVED = dt.date(2022, 4, 13)


def day(text):
    """An ISO date as a day number, or None."""
    try:
        return dt.date.fromisoformat((text or "")[:10]).toordinal()
    except ValueError:
        return None


def iso(number):
    return dt.date.fromordinal(int(number)).isoformat()


def build_aiid(folder, read_on):
    """When each incident happened and when it got into the database.

    A record's identifier holds the second it was created. For the records stamped again in the
    move, the date is that of the first report anyone sent in.
    """
    csv.field_size_limit(10**9)
    folder = Path(folder)
    with open(folder / "reports.csv", encoding="utf-8-sig", newline="") as f:
        sent = {r["report_number"]: day(r["date_submitted"]) for r in csv.DictReader(f)}
    rows, skipped = [], 0
    with open(folder / "incidents.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            happened = day(r["date"])
            stamp = int(re.search(r"[0-9a-f]{24}", r["_id"]).group()[:8], 16)
            created = dt.datetime.fromtimestamp(stamp, dt.timezone.utc).date()
            entered, how = created.toordinal(), "record"
            if created <= MOVED:
                first = [sent[str(n)] for n in ast.literal_eval(r["reports"]) if sent.get(str(n))]
                entered, how = (min(first), "first report") if first else (None, "")
            if happened is None or entered is None:
                skipped += 1
                continue
            rows.append((int(r["incident_id"]), iso(happened), iso(entered), how))
    rows.sort()
    write("aiid.csv", ("incident", "happened", "entered", "entered_from"), rows)
    write("aiid_read_on.csv", ("read_on",), [(iso(day(read_on)),)])
    print(f"{len(rows)} incidents, {skipped} without a date")


def build_copies(folder):
    """How many incidents of each year the database really showed in some older weekly backups."""
    csv.field_size_limit(10**9)
    rows = []
    for path in sorted(Path(folder).glob("backup-*.tar.bz2")):
        read_on = "-".join(re.match(r"backup-(\d{4})(\d\d)(\d\d)", path.name).groups())
        with tarfile.open(path) as tar:
            name = next(n for n in tar.getnames() if n.endswith("/incidents.csv"))
            lines = list(csv.DictReader(io.TextIOWrapper(tar.extractfile(name), encoding="utf-8-sig", newline="")))
        # until April 2022 this file had a line for each report, and the date under another name
        happened = {r["incident_id"]: day(r.get("date") or r.get("incident_date")) for r in lines}
        years = Counter(dt.date.fromordinal(d).year for d in happened.values() if d)
        rows += [(read_on, y, years[y]) for y in sorted(years) if y >= 2012]
        print(read_on, len(happened), "incidents,", sum(d is None for d in happened.values()), "without a date")
    write("aiid_copies.csv", ("read_on", "year", "incidents"), rows)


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
    {"aiid": build_aiid, "copies": build_copies, "courts": build_courts}[sys.argv[1]](*sys.argv[2:])
