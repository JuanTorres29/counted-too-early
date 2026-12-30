"""The page that reads the database again every week.

    python -m early.live                    downloads the last weekly backup
    python -m early.live BACKUP.tar.bz2     reads one that is already here

It writes `site/` and one line in `live/history.csv`. The study in the README does not move with it:
its data stay as they were on 21 December 2026.
"""
import csv
import datetime as dt
import io
import json
import re
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

import numpy as np

from . import knew
from .backtest import METHODS, RESULTS, WAIT, YEAR, how_it_went, miss, ratios, sorted_by_age, twelve_months
from .curve import OLD, age_of_arrivals, arrival_curve, expected, month_start
from .data import DATA, MOVED, Record, created, day, iso, read, write
from .kinds import by_chance
from .now import middle, past_answers, years_on

SNAPSHOTS = "https://incidentdatabase.ai/research/snapshots/"
LIVE = DATA.parent / "live"
SITE = DATA.parent / "site"
SETTLED = 14           # a month is read once it has been over for two weeks
TOO_EARLY = 1 / 3      # with less than this on record, a month says nothing yet
MONTHS = 18            # how many of them the page draws
SINCE = 2024           # the method works since then: see the backtest in the README
OWN_GOALS = "7.1"


# --- the backup ---------------------------------------------------------------------------------

def fetch(address):
    """Opens an address. The name is there because the store of the backups turns away the one Python gives itself."""
    return urllib.request.urlopen(urllib.request.Request(address, headers={"User-Agent": "weekly-incident-count/1.0"}), timeout=60)


def last_backup():
    """Address of the most recent weekly backup."""
    with fetch(SNAPSHOTS) as page:
        found = re.findall(r'https://[^"\s]+/backup-\d{14}\.tar\.bz2', page.read().decode("utf-8"))
    return max(found, key=lambda address: address.rsplit("backup-", 1)[1])


def date_of(name):
    return dt.date(*map(int, re.search(r"backup-(\d{4})(\d\d)(\d\d)", str(name)).groups())).toordinal()


def open_backup(path):
    """Its incidents, in the columns of data/aiid.csv that are used here, and the names of the kinds."""
    wanted, found = {"incidents.csv", "reports.csv", "classifications_MIT.csv"}, {}
    csv.field_size_limit(10**9)
    with tarfile.open(path) as tar:
        for member in tar:
            name = member.name.rsplit("/", 1)[-1]
            if name in wanted:
                found[name] = list(csv.DictReader(io.StringIO(tar.extractfile(member).read().decode("utf-8-sig"))))
                if len(found) == len(wanted):
                    break
    classes, kinds = {}, {}
    for r in found["classifications_MIT.csv"]:
        kind, name = r["Risk Subdomain"].split(". ", 1)
        kinds[kind] = name
        classes[int(r["Incident ID"])] = r["Entity"], kind
    published = {r["report_number"]: day(r["date_published"]) for r in found["reports.csv"]}
    # the oldest ones were stamped again when the database moved: their day comes from the study
    old = {int(r["incident"]): r["entered"] for r in read("aiid.csv") if r["entered_from"] != "record"}
    rows = []
    for r in found["incidents.csv"]:
        number, entered = int(r["incident_id"]), created(r["_id"])
        if day(r["date"]) is None:
            continue
        who, kind = classes.get(number, ("", ""))
        news = [d for n in re.findall(r"\d+", r["reports"]) if (d := published.get(n))]
        rows.append({"incident": number, "happened": r["date"][:10], "caused_by": who, "kind": kind,
                     "first_news": iso(min(news)) if news else "",
                     "entered": old[number] if entered <= MOVED else entered.isoformat()})
    return sorted(rows, key=lambda r: r["incident"]), kinds


def record_of(rows, today, keep=lambda r: True):
    chosen = [r for r in rows if keep(r)]
    return Record([day(r["happened"]) for r in chosen], [day(r["entered"]) for r in chosen], last=today,
                  news=[day(r["first_news"]) or np.nan for r in chosen])


def problems(rows, today, history, now):
    """What would make this week's page wrong. Empty if all is well."""
    found = []
    study = read("aiid.csv")
    then = day(read("aiid_read_on.csv")[0]["read_on"])
    again = sum(day(r["entered"]) <= then for r in rows)
    if abs(again - len(study)) > 0.01 * len(study):
        found.append(f"the backup gives {again} incidents for {iso(then)}, and the study has {len(study)}")
    if now - today > 21:
        found.append(f"the last backup is from {iso(today)}")
    if history:
        before = history[-1]
        if day(before["read_on"]) > today:
            found.append(f"the last backup, of {iso(today)}, is older than the one of {before['read_on']}")
        came = len(rows) - int(before["incidents"])
        if came < -0.01 * len(rows) or came > 200:
            found.append(f"{came:+d} incidents since {before['read_on']}")
    unsorted = sum(r["kind"] == "" for r in rows) / len(rows)
    if unsorted > 0.05:
        found.append(f"{unsorted:.0%} of the incidents have no kind")
    return found


# --- what the page says -------------------------------------------------------------------------

def last_months(today):
    """The last twelve whole months, once the last one has been over for two weeks: (first day, day after)."""
    d = dt.date.fromordinal(today - SETTLED)
    return month_start(d.year, d.month - 12), month_start(d.year, d.month)


def year_and_month(number):
    d = dt.date.fromordinal(number)
    return d.year, d.month


def in_a_year(record, first, after, today):
    """What the record will show of those twelve months a year from now, and its range.

    The range takes in most past answers to the same question, and what each of the last four years
    grew between the same two dates."""
    year, month = year_and_month(after - 1)
    guess = expected(record, year, today, today + YEAR, months=range(month - 11, month + 1))
    answers = [guess * a for a in middle(past_answers(record, today - (after - 1), YEAR, SINCE))]
    seen, grown = record.count(first, after, today), []
    for k in range(1, 5):
        there = years_on(first, -k), years_on(after, -k)
        grown.append(seen * record.count(*there, years_on(today + YEAR, -k)) / record.count(*there, years_on(today, -k)))
    return guess, min(answers + grown), max(answers + grown)


def month_by_month(record, today, how_many=MONTHS):
    """(month, on record, share of what there will be in a year that is already in)."""
    share = arrival_curve(record, today)
    year, month = year_and_month(today)
    for back in range(how_many - 1, -1, -1):
        first, after = month_start(year, month - back), month_start(year, month - back + 1)
        days = np.arange(first, min(after, today + 1))
        now, then = (share[np.minimum(t - days, len(share) - 1)].sum() for t in (today, today + YEAR))
        yield iso(first)[:7], int(record.count(first, after, today)), now / then


def track(record, today):
    """Every month since 2024: as read four weeks after it closed, as estimated that day, and a year later."""
    for year in range(SINCE, year_and_month(today)[0] + 1):
        for month in range(1, 13):
            first, after = month_start(year, month - 11), month_start(year, month + 1)
            on = after - 1 + WAIT
            if on > today:
                return
            guess = expected(record, year, on, on + YEAR, months=range(month - 11, month + 1))
            later = int(record.count(first, after, on + YEAR)) if on + YEAR <= today else None
            yield iso(after - 1), int(record.count(first, after, on)), round(guess), later


def compared(rows, kinds, first, after, today):
    """This year beside the one before, for each cause and for each kind that has something to say."""
    groups = [("all", "All of them", lambda r: True), ("AI", "Caused by the AI system", lambda r: r["caused_by"] == "AI"),
              ("Human", "Caused by a person", lambda r: r["caused_by"] == "Human")]
    groups += [(k, name, lambda r, k=k: r["kind"] == k) for k, name in sorted(kinds.items())]
    before = years_on(first, -1), years_on(after, -1)
    for short, name, keep in groups:
        record = record_of(rows, today, keep)
        here, young, old = (int(record.count(*days, t)) for days, t in
                            (((first, after), today), (before, years_on(today, -1)), (before, today)))
        if short in ("all", "AI", "Human", OWN_GOALS) or here + old >= 40:
            fair = [here / young - 1, *by_chance(young, here)] if here and young else None
            yield {"group": short, "name": name, "now": here, "before_at_this_age": young, "before": old,
                   "in_a_chart": here / old - 1 if old else None, "same_age": fair}


def promised(record, today):
    """The forecasts of the study, and what became of them."""
    for r in read("forecast.csv", RESULTS):
        year, on = int(r["year"]), day(r["on"])
        shown = int(record.count(month_start(year, 1), month_start(year + 1, 1), on)) if today >= on - 4 else None
        yield {"what": f"Incidents of {year}", "on": r["on"], "expected": int(r["expected"]), "low": int(r["low"]),
               "high": int(r["high"]), "shown": shown}


def picture(rows, kinds, today):
    record = record_of(rows, today)
    first, after = last_months(today)
    guess, low, high = in_a_year(record, first, after, today)
    before = years_on(first, -1), years_on(after, -1)
    every = [r for y in range(2022, year_and_month(today)[0] + 1) for m in range(1, 13) if (r := twelve_months(record, y, m))]
    tested = [r for r in every if int(r["period_end"][:4]) >= SINCE]
    return {
        "read_on": iso(today), "first": iso(first), "last": iso(after - 1), "incidents": len(rows),
        "on_record": int(record.count(first, after, today)), "expected": round(guess), "low": round(low), "high": round(high),
        "before_now": int(record.count(*before, today)),
        "before_at_this_age": int(record.count(*before, years_on(today, -1))),
        "months": [(m, n, round(s, 3)) for m, n, s in month_by_month(record, today)],
        "track": list(track(record, today)),
        "miss": {m: round(miss(ratios(tested, m)), 3) for m in METHODS}, "tested": len(tested),
        "age": [age_of_arrivals(record, today), age_of_arrivals(record, years_on(today, -1))], "old": OLD,
        "by_age": [{k: round(v, 3) if isinstance(v, float) else v for k, v in how_it_went(part).items()} for part in sorted_by_age(every)],
        "groups": list(compared(rows, kinds, first, after, today)),
        "forecasts": list(promised(record, today)),
    }


# --- the files ----------------------------------------------------------------------------------

HISTORY = ("read_on", "incidents", "first", "last", "on_record", "expected", "low", "high", "before_at_this_age", "before_now")


def remember(p, history):
    """This week's line. If the same backup is read again, it takes the place of the one there was."""
    lines = [r for r in history if r["read_on"] != p["read_on"]] + [{k: p[k] for k in HISTORY}]
    write("history.csv", HISTORY, [[r[k] for k in HISTORY] for r in sorted(lines, key=lambda r: r["read_on"])], LIVE)


def publish(p):
    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(LIVE / "fonts", SITE / "fonts")
    page = (LIVE / "page.html").read_text(encoding="utf-8")
    data = json.dumps(p, separators=(",", ":")).replace("</", "<\\/")
    (SITE / "index.html").write_text(page.replace("/*DATA*/null", data), encoding="utf-8", newline="\n")
    write("months.csv", ("month", "on_record", "share_of_next_year_already_in"), p["months"], SITE)
    write("track.csv", ("twelve_months_to", "as_read_four_weeks_later", "estimate_that_day", "a_year_later"),
          [["" if v is None else v for v in r] for r in p["track"]], SITE)
    shutil.copy(LIVE / "history.csv", SITE / "history.csv")
    knew.publish(SITE)


def main(path=None):
    history = read("history.csv", LIVE) if (LIVE / "history.csv").exists() else []
    with tempfile.TemporaryDirectory() as folder:
        if path is None:
            address = last_backup()
            path = Path(folder) / address.rsplit("/", 1)[1]
            print("Downloading", address)
            with fetch(address) as here, open(path, "wb") as there:
                shutil.copyfileobj(here, there)
            now = dt.date.today().toordinal()
        else:
            now = date_of(path)
        rows, kinds = open_backup(path)
        today = date_of(path)
    wrong = problems(rows, today, history, now)
    if wrong:
        sys.exit("Nothing is published: " + "; ".join(wrong))
    p = picture(rows, kinds, today)
    remember(p, history)
    publish(p)
    print(f"{p['read_on']}: {p['on_record']} incidents from {p['first']} to {p['last']}, about {p['expected']} in a year "
          f"({p['low']} to {p['high']}). The year before had {p['before_at_this_age']} at this age and has {p['before_now']} now")


if __name__ == "__main__":
    main(*sys.argv[1:])
