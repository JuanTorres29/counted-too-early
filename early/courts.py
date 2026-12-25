"""The same question for a second record: court decisions that found invented material in a filing.

    python -m early.courts
"""
from .backtest import RESULTS
from .curve import month_start
from .data import court_copies, day, iso, write

QUARTERS = [(2025, 7), (2025, 10), (2026, 1), (2026, 4), (2026, 7), (2026, 10)]
YOUNG = 60


def name(year, month):
    return f"{year} Q{(month + 2) // 3}"


def climb(copies, year, month):
    """Decisions of a quarter on the list, in every copy made since it began: (days since then, cases)."""
    first, after = month_start(year, month), month_start(year, month + 3)
    return [(0, 0)] + [(copy - first, sum(n for d, n in cases.items() if first <= d < after))
                       for copy, cases in copies.items() if copy > first]


def at_age(points, age):
    """The count at that age, on a straight line between the copy before and the copy after."""
    for (a, before), (b, then) in zip(points, points[1:]):
        if a <= age <= b:
            return before + (then - before) * (age - a) / (b - a)
    return None


def intake(copies, first, last):
    """Cases that came in each week between two copies, and how many had been decided in the last sixty days."""
    dates = [c for c in copies if first <= c <= last]
    new = young = 0.0
    for before, copy in zip(dates, dates[1:]):
        for decided, cases in copies[copy].items():
            came = max(0, cases - copies[before].get(decided, 0))
            new += came
            # the day it came in is not known, only that it was between the two copies
            days = range(max(before + 1, decided), copy + 1)
            young += came * sum(d - decided <= YOUNG for d in days) / len(days)
    weeks = (dates[-1] - dates[0]) / 7
    return new / weeks, young / weeks


def main():
    copies = court_copies()
    last = max(copies)
    age = last - month_start(2026, 10)
    rows = []
    for year, month in QUARTERS:
        points = climb(copies, year, month)
        then = at_age(points, age)
        rows.append((name(year, month), age, round(then), points[-1][1]))
        print(f"  {name(year, month)}: {then:.0f} when it was {age} days old, {points[-1][1]} on {iso(last)}")
    write("courts_same_age.csv", ("quarter", "days_since_it_began", "then", "today"), rows, RESULTS)

    rows = []
    for a, b in (("2026-06-27", "2026-09-27"), ("2026-09-27", "2026-12-25")):
        new, young = intake(copies, day(a), day(b))
        rows.append((a, b, round(new, 1), round(young, 1), round(new - young, 1)))
        print(f"  {a} to {b}: {new:.0f} cases a week came in, {young:.0f} of them decided in the last {YOUNG} days")
    write("courts_intake.csv", ("from", "to", "a_week", f"up_to_{YOUNG}_days_old", "older"), rows, RESULTS)


if __name__ == "__main__":
    main()
