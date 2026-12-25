"""The three charts already printed, against the dates in the database.

    python -m early.printed

The AI Index has drawn the yearly count of the AI Incident Database in 2024, 2025 and 2026. If
the entry dates are right, there must be a day on which the database showed exactly those bars.
"""
import datetime as dt

from .data import DATA, aiid, iso, read, write
from .curve import month_start

RESULTS = DATA.parent / "results"


def bars():
    editions = {}
    for r in read("ai_index.csv"):
        editions.setdefault(int(r["edition"]), {})[int(r["year"])] = int(r["bar"])
    return editions


def best_days(record, chart, first, last):
    """The days on which the reconstruction is closest to the chart, and what is left over."""
    found = {}
    for today in range(first, last + 1):
        gap = {y: int(record.count(month_start(y, 1), month_start(y + 1, 1), today)) - n for y, n in chart.items()}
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


if __name__ == "__main__":
    main()
