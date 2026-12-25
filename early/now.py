"""What the database shows today, what it will show later, and how wrong such guesses have been.

    python -m early.now
"""
import datetime as dt

import numpy as np

from .backtest import RESULTS, ratios, twelve_months
from .curve import expected, month_start
from .data import aiid, day, iso, write

TARGETS = ("2027-01-28", "2027-12-21")


def past_answers(record, wait, ahead, since=2024):
    """The same guess, made at the same point of every twelve-month period that ended since then:
    how many times the guess the record showed in the end."""
    rows = [twelve_months(record, y, m, wait, ahead) for y in range(since, 2027) for m in range(1, 13)]
    return [1 / r for r in ratios([r for r in rows if r], "curve")]


def middle(answers, part=0.8):
    """The range that held that part of them."""
    return np.quantile(answers, [(1 - part) / 2, (1 + part) / 2])


def main():
    record = aiid()
    today = record.last
    d = dt.date.fromordinal(today)
    print(f"Read on {iso(today)}")
    same_age, rows = [], []
    for y in range(2021, 2027):
        first, after = month_start(y, 1), month_start(y + 1, 1)
        then = record.count(first, after, d.replace(year=y).toordinal())
        read = record.count(first, after, month_start(y + 1, 1) + 27) if y < 2026 else float("nan")
        same_age.append((y, int(then), "" if y == 2026 else int(read), int(record.count(first, after, today))))
        print(f"  {y}: {then:.0f} on 21 December of that year, {read:.0f} on 28 January, {same_age[-1][3]} today")
    write("same_age.csv", ("year", "on_21_december", "on_28_january_after", "today"), same_age, RESULTS)
    arrivals = []
    for y in range(2022, 2027):
        came = (record.entered >= month_start(y, 1)) & (record.entered < month_start(y + 1, 1))
        age = int(np.median((record.entered - record.happened)[came]))
        arrivals.append((y, int(came.sum()), age))
        print(f"  {came.sum()} incidents came in during {y}, and half of them were more than {age} days old")
    write("arrivals.csv", ("year", "came_in", "median_age_in_days"), arrivals, RESULTS)
    for y in (2025, 2026):
        for target in TARGETS:
            later = day(target)
            guess = expected(record, y, today, later)
            wait = today - (month_start(y + 1, 1) - 1)
            answers = past_answers(record, wait, later - today)
            low, high = guess * middle(answers)
            rows.append((y, iso(today), same_age[y - 2021][3], target, round(guess), round(low), round(high), len(answers)))
            print(f"  {y} on {target}: {guess:.0f} ({low:.0f} to {high:.0f}), {len(answers)} past guesses")
    write("forecast.csv", ("year", "read_on", "count", "on", "expected", "low", "high", "past_guesses"), rows, RESULTS)


if __name__ == "__main__":
    main()
