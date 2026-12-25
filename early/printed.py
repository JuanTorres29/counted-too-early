"""Are the rebuilt dates right? Two checks against what the database really showed.

    python -m early.printed

The AI Index has drawn the yearly count of the AI Incident Database in 2024, 2025 and 2026: there
must be a day on which the rebuilt counts are those bars. And the database keeps its weekly
backups since 2021: seven of them are counted here as they were.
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
    copies = {}
    for r in read("aiid_copies.csv"):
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

    rows = []
    for read_on, shown in backups().items():
        gap = [whole_year(record, y, day(read_on)) - n for y, n in shown.items()]
        rows.append((read_on, sum(shown.values()), sum(shown.values()) + sum(gap), sum(abs(g) for g in gap)))
        print(f"Backup of {read_on}: {rows[-1][1]} incidents since 2012, rebuilt {rows[-1][2]}, "
              f"{rows[-1][3]} missing or extra when counted year by year")
        for edition, chart in bars().items():
            same = sum(shown.get(y) == n for y, n in chart.items())
            if same == len(chart):
                print(f"  It shows the {same} bars of the {edition} edition")
    write("backups.csv", ("read_on", "shown", "rebuilt", "off_year_by_year"), rows, RESULTS)


if __name__ == "__main__":
    main()
