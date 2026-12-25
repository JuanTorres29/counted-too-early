"""Are the rebuilt dates right? Two checks against what the database really showed.

    python -m early.printed

The AI Index has drawn the yearly count of the AI Incident Database in 2024, 2025 and 2026: there
must be a day on which the rebuilt counts are those bars. And the database keeps its weekly
backups since 2021: every incident must have got in between the last backup without it and the
first one with it.
"""
import datetime as dt

from .data import DATA, aiid, day, iso, read, write
from .curve import month_start

RESULTS = DATA.parent / "results"


def bars():
    editions = {}
    for r in read("ai_index.csv"):
        editions.setdefault(int(r["edition"]), {})[int(r["year"])] = int(r["bar"])
    return editions


def backups():
    """What each backup showed: {day: {year: incidents}}."""
    copies = {}
    for r in read("aiid_backups.csv"):
        copies.setdefault(r["read_on"], {})[int(r["year"])] = int(r["incidents"])
    return copies


def whole_year(record, year, today):
    return int(record.count(month_start(year, 1), month_start(year + 1, 1), today))


def best_days(record, chart, first, last):
    """The days on which the reconstruction is closest to the chart, and what is left over."""
    found = {}
    for today in range(first, last + 1):
        gap = {y: whole_year(record, y, today) - n for y, n in chart.items()}
        found.setdefault(sum(abs(g) for g in gap.values()), []).append((today, gap))
    least = min(found)
    return least, found[least]


def got_in_on_time():
    """Of the incidents that are in some backup, how many have a day of entry that agrees with them."""
    entered = {r["incident"]: r["entered"] for r in read("aiid.csv")}
    agrees = [r["not_yet_on"] <= entered[r["incident"]] <= r["there_on"]
              for r in read("aiid_first_seen.csv") if r["incident"] in entered]
    return sum(agrees), len(agrees)


def main():
    record, rows = aiid(), []
    for edition, chart in bars().items():
        first, last = dt.date(edition - 1, 12, 1).toordinal(), dt.date(edition, 4, 1).toordinal()
        off, days = best_days(record, chart, first, last)
        gap = days[0][1]
        exact = sum(g == 0 for g in gap.values())
        print(f"{edition}: read between {iso(days[0][0])} and {iso(days[-1][0])}, "
              f"{exact} of {len(chart)} bars exact, off by {off} in all: { {y: g for y, g in gap.items() if g} }")
        for y, n in chart.items():
            rows.append((edition, y, n, n + gap[y], iso(days[0][0]), iso(days[-1][0])))
    write("printed.csv", ("edition", "year", "printed", "rebuilt", "read_from", "read_to"), rows, RESULTS)

    print("{} of {} incidents got in between the last backup without them and the first one with them".format(
        *got_in_on_time()))
    rows = []
    for read_on, shown in backups().items():
        rebuilt = sum(whole_year(record, y, day(read_on)) for y in shown)
        rows.append((read_on, sum(shown.values()), rebuilt))
        for edition, chart in bars().items():
            if all(shown.get(y) == n for y, n in chart.items()):
                print(f"The backup of {read_on} shows the {len(chart)} bars of the {edition} edition")
    write("backups.csv", ("read_on", "shown_since_2012", "rebuilt_since_2012"), rows, RESULTS)
    print(f"{len(rows)} backups: the rebuilt count is never off by more than {max(abs(a - b) for _, a, b in rows)}")


if __name__ == "__main__":
    main()
