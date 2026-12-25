"""The same reading of a second record: court decisions that found invented material in a filing.

    python -m early.courts
"""
import datetime as dt

from .backtest import RESULTS, miss
from .curve import expected, month_start
from .data import courts, day, iso, read, write

QUARTERS = [(2025, 7), (2025, 10), (2026, 1), (2026, 4), (2026, 7), (2026, 10)]


def name(year, month):
    return f"{year} Q{(month + 2) // 3}"


def copies():
    return sorted({day(r["read_on"]) for r in read("courts.csv")})


def same_age(record, age):
    """Cases of each quarter in the copy closest to that many days after the quarter began."""
    out = []
    for year, month in QUARTERS:
        first, after = month_start(year, month), month_start(year, month + 3)
        copy = min(copies(), key=lambda c: abs(c - first - age))
        out.append((name(year, month), iso(copy), copy - first, round(record.count(first, after, copy)),
                    round(record.count(first, after, record.last))))
    return out


def past_guesses(record):
    """From each copy, the last three whole months as they would look about ninety days later."""
    rows = []
    for today in copies():
        after_wait = [c for c in copies() if c >= today + 80]
        d = dt.date.fromordinal(today)
        if d < dt.date(2025, 10, 1) or not after_wait:
            continue
        later, months = after_wait[0], range(d.month - 3, d.month)
        first, after = month_start(d.year, d.month - 3), month_start(d.year, d.month)
        rows.append((iso(today), iso(later), round(record.count(first, after, today)),
                     round(expected(record, d.year, today, later, months)), round(record.count(first, after, later))))
    return rows


def main():
    record = courts()
    today = record.last
    ages = same_age(record, today - month_start(2026, 10))
    print("Quarter, copy, days since it began, cases then, cases today")
    for row in ages:
        print("  ", *row)
    write("courts_same_age.csv", ("quarter", "copy", "days_since_start", "then", "today"), ages, RESULTS)

    guesses = past_guesses(record)
    write("courts_backtest.csv", ("read_on", "checked_on", "as_read", "curve", "later"), guesses, RESULTS)
    raw, curve = ([g[k] / g[4] for g in guesses] for k in (2, 3))
    print(f"{len(guesses)} past readings, average miss {miss(raw):.0%} as read, {miss(curve):.0%} with the curve")

    for first, last in (("2026-06-28", "2026-09-27"), ("2026-09-28", "2026-12-25")):
        came = (record.entered >= day(first)) & (record.entered <= day(last))
        weeks = (day(last) - day(first) + 1) / 7
        young = came & (record.entered - record.happened <= 60)
        print(f"{first} to {last}: {record.weight[came].sum() / weeks:.0f} cases came in a week, "
              f"{record.weight[young].sum() / weeks:.0f} of them decided in the 60 days before")


if __name__ == "__main__":
    main()
