"""What the database shows today, what it will show later, and how wrong such guesses have been.

    python -m early.now
"""
import datetime as dt

import numpy as np

from .backtest import RESULTS, ratios, twelve_months
from .curve import expected, month_start
from .data import aiid, day, iso, write
from .printed import whole_year

TARGETS = ((2025, "2027-01-28"), (2026, "2027-01-28"), (2026, "2027-12-21"))


def years_on(number, years):
    """The same day of the calendar, that many years later."""
    d = dt.date.fromordinal(number)
    return d.replace(year=d.year + years).toordinal()


def past_answers(record, wait, ahead, since=2024):
    """The same guess, made at the same point of every twelve-month period that ended since then:
    how many times the guess the record showed in the end."""
    last = dt.date.fromordinal(record.last).year
    rows = [twelve_months(record, y, m, wait, ahead) for y in range(since, last + 1) for m in range(1, 13)]
    return [1 / r for r in ratios([r for r in rows if r], "curve")]


def middle(answers, part=0.8):
    """The lowest and the highest, once at most a tenth is left out at each end."""
    return (np.quantile(answers, (1 - part) / 2, method="lower"),
            np.quantile(answers, (1 + part) / 2, method="higher"))


def as_the_years_before(record, year, today, later, back=4):
    """The count of today, if it grows as each of the last four years grew between the same two dates."""
    return [whole_year(record, year, today) * whole_year(record, year - k, years_on(later, -k))
            / whole_year(record, year - k, years_on(today, -k)) for k in range(1, back + 1)]


def main():
    record = aiid()
    today = record.last
    print(f"Read on {iso(today)}")
    same_age, rows = [], []
    for y in range(2021, 2027):
        then = whole_year(record, y, years_on(today, y - 2026))
        read = whole_year(record, y, month_start(y + 1, 1) + 27) if y < 2026 else float("nan")
        same_age.append((y, then, "" if y == 2026 else read, whole_year(record, y, today)))
        print(f"  {y}: {then:.0f} on 21 December of that year, {read:.0f} on 28 January, {same_age[-1][3]} today")
    write("same_age.csv", ("year", "on_21_december", "on_28_january_after", "today"), same_age, RESULTS)

    print("Growth over the year before, both at the same age, and what became of it")
    held = []
    for y in range(2022, 2027):
        for later in range(0, 2026 - y + 1):
            here, before = (whole_year(record, v, years_on(today, v + later - 2026)) for v in (y, y - 1))
            held.append((y, y - 1, later, here, before, f"{here / before - 1:.3f}"))
        print(f"  {y} over {y - 1}: " + ", ".join(f"{float(r[5]):+.0%}" for r in held if r[0] == y))
    write("growth_at_the_same_age.csv", ("year", "over", "years_later", "count", "count_before", "growth"), held, RESULTS)

    arrivals = []
    for y in range(2022, 2027):
        came = (record.entered >= month_start(y, 1)) & (record.entered < month_start(y + 1, 1))
        age = int(np.median((record.entered - record.happened)[came]))
        arrivals.append((y, int(came.sum()), age))
        print(f"  {came.sum()} incidents came in during {y}, and half of them were more than {age} days old")
    write("arrivals.csv", ("year", "came_in", "median_age_in_days"), arrivals, RESULTS)

    for y, target in TARGETS:
        later = day(target)
        guess = expected(record, y, today, later)
        answers = past_answers(record, today - (month_start(y + 1, 1) - 1), later - today)
        inner = [guess * a for a in middle(answers)]
        grown = as_the_years_before(record, y, today, later)
        low, high = min(inner + grown), max(inner + grown)
        rows.append((y, iso(today), whole_year(record, y, today), target, round(guess), round(low), round(high),
                     len(answers), round(inner[0]), round(inner[1]), round(min(grown)), round(max(grown))))
        print(f"  {y} on {target}: {guess:.0f} ({low:.0f} to {high:.0f}). {len(answers)} past guesses: "
              f"{inner[0]:.0f} to {inner[1]:.0f}. Growing like the four years before: "
              + ", ".join(f"{g:.0f}" for g in grown))
    write("forecast.csv", ("year", "read_on", "count", "on", "expected", "low", "high", "past_guesses",
                           "past_guesses_low", "past_guesses_high", "past_years_low", "past_years_high"), rows, RESULTS)


if __name__ == "__main__":
    main()
