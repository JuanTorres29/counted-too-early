"""Four public records, reduced to dates and classes.

    python -m early.data aiid   FOLDER 2026-12-21 BACKUPS    an unpacked weekly backup of the AI Incident Database,
                                                             its date, and a folder with older ones as they come
    python -m early.data courts FOLDER                       dated copies of the court list, YYYYMMDDhhmmss.csv
    python -m early.data rogue  FILE                         the incidents.csv that Rogue AI Tracker publishes
    python -m early.data openai PAGE FOLDER                  the page where OpenAI lists its reports, and a folder with the page of each one

Nothing else is kept: no titles and no text. The first one needs `pip install pymongo`.
"""
import calendar
import csv
import datetime as dt
import json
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
    """When each incident happened, when the first news about it came out, when it got into the database,
    and the class that MIT's AI Risk Repository gives it."""
    copies = older_backups(backups)
    before = [records for day_of_it, records in copies.items() if day_of_it < MOVED.toordinal()][-1]
    csv.field_size_limit(10**9)
    with open(Path(folder) / "reports.csv", encoding="utf-8-sig", newline="") as f:
        published = {int(r["report_number"]): day(r["date_published"]) for r in csv.DictReader(f)}
    classes, kinds = {}, {}
    with open(Path(folder) / "classifications_MIT.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            kind, name = r["Risk Subdomain"].split(". ", 1)
            kinds[kind] = name
            classes[int(r["Incident ID"])] = r["Entity"], kind, r["Prompt Version"]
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
            news = [published[int(n)] for n in re.findall(r"\d+", r["reports"]) if published.get(int(n))]
            rows.append((int(r["incident_id"]), iso(happened), iso(min(news)) if news else "", entered.isoformat(), how,
                         *classes.get(int(r["incident_id"]), ("", "", ""))))
    rows.sort()
    write("aiid.csv", ("incident", "happened", "first_news", "entered", "entered_from", "caused_by", "kind",
                       "classified_by"), rows)
    write("aiid_read_on.csv", ("read_on",), [(read_on,)])
    write("kinds.csv", ("kind", "name"), sorted(kinds.items()))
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


def build_rogue(file):
    """When each incident of an AI agent happened, when it was first reported, and who started it.

    Only those with a date for the event itself. If just the month is known, the last day of it counts."""
    rows = []
    with open(file, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["date_basis"] != "source-event-date":
                continue
            happened = r["occurred_at"][:10]
            if len(happened) == 7:
                year, month = map(int, happened.split("-"))
                happened = f"{happened}-{calendar.monthrange(year, month)[1]}"
            started_by = {"agent-initiated": "the agent", "human-directed": "a person"}[r["evidence_attribution"]]
            rows.append((happened, r["reported_at"][:10], started_by, r["slug"]))
    write("rogue.csv", ("happened", "reported", "started_by", "page"), sorted(rows))
    print(f"{len(rows)} incidents, {sum(r[2] == 'the agent' for r in rows)} of them started by the agent")


DISCOVERED = re.compile(r"Discover(?:ed|y)(?: date)?: (By )?([A-Z][a-z]{2} \d{1,2}, \d{4})")


def discovered(text):
    """The first day of discovery that the page of a report gives, and `or before` if it says that it was by that day."""
    found = DISCOVERED.search(text)
    if not found:
        return "", ""
    return dt.datetime.strptime(found[2], "%b %d, %Y").date().isoformat(), "or before" if found[1] else ""


def build_openai(page, folder):
    """The days that OpenAI gives for each of its reports: when it happened, was discovered and was posted.

    Of several incidents in one report, the first counts. Its notices give one day only, and are left out.
    The list leaves out some of the days of discovery, and the page of the report has them. FOLDER holds
    those pages, each one saved with the last part of its address as its name."""
    text = Path(page).read_text(encoding="utf-8").replace('\\"', '"')
    start = text.rindex('"items":[', 0, text.index('"reportDates"')) + len('"items":')
    items, _ = json.JSONDecoder(strict=False).raw_decode(text, start)
    rows, only_there = [], 0
    for item in items:
        if "reports" in item["filters"]["type"]:
            days, name = item["reportDates"], item["href"].rstrip("/").rsplit("/", 1)[1]
            listed = min(days.get("discovered") or [""]), "or before" if days.get("discoveredBy") else ""
            printed = discovered((Path(folder) / f"{name}.html").read_text(encoding="utf-8"))
            if listed[0] and listed != printed:
                raise ValueError(f"The list says {listed} and the page says {printed}: {name}")
            only_there += printed[0] != listed[0]
            rows.append((min(days.get("incidents") or [""]), *printed, days.get("firstPosted") or "", name))
    write("openai.csv", ("happened", "discovered", "that_day", "posted", "page"), sorted(rows))
    print(f"{len(rows)} reports. The day of discovery of {only_there} is only on their own page")


def write(name, header, rows, folder=DATA):
    with open(Path(folder) / name, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def read(name, folder=DATA):
    with open(Path(folder) / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Record:
    """Events, when each one got on record and, if it is known, when the first news about it came out."""

    def __init__(self, happened, entered, weight=None, last=None, news=None):
        self.happened = np.asarray(happened, dtype=int)
        self.entered = np.asarray(entered, dtype=int)
        self.news = None if news is None else np.asarray(news, float)
        self.weight = np.ones(len(self.happened)) if weight is None else np.asarray(weight, float)
        self.last = int(self.entered.max()) if last is None else last

    def count(self, first, after, today):
        """Events from day `first` until the day before `after`, as the record stood on `today`."""
        keep = (self.happened >= first) & (self.happened < after) & (self.entered <= today)
        return float(self.weight[keep].sum())


def aiid(keep=lambda r: True):
    """The AI Incident Database, as of the day of the weekly backup: all of it, or the incidents that `keep` wants."""
    rows = [r for r in read("aiid.csv") if keep(r)]
    return Record([day(r["happened"]) for r in rows], [day(r["entered"]) for r in rows],
                  last=day(read("aiid_read_on.csv")[0]["read_on"]),
                  news=[day(r["first_news"]) or np.nan for r in rows])


def court_copies():
    """The court list, copy by copy: {day of the copy: {day of the decision: cases}}."""
    copies = {}
    for r in read("courts.csv"):
        copies.setdefault(day(r["read_on"]), {})[day(r["decided_on"])] = int(r["cases"])
    return dict(sorted(copies.items()))


if __name__ == "__main__":
    {"aiid": build_aiid, "courts": build_courts, "rogue": build_rogue, "openai": build_openai}[sys.argv[1]](*sys.argv[2:])
