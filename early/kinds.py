"""What is behind the total: the same comparison, by who caused the incident and by kind of risk.

    python -m early.kinds

MIT's AI Incident Tracker sorts every incident of the database with a program, and draws the count of
each year. Here each group is read at the same age: what was on record of 2025 on 21 December 2025,
beside what is on record of 2026 today.

It also tests the estimate of early/backtest.py for each group. A small one has few arrivals to learn
from, so it is tried twice: with its own curve, and with the curve of all the incidents.
"""
import numpy as np

from .backtest import miss, period
from .curve import expected
from .data import aiid, day, read, write
from .news import RESULTS
from .now import years_on
from .printed import whole_year

# Until then one version of the program sorted everything. It changed twice in the autumn of 2026.
ONE_VERSION = "2026-08-31"

ENOUGH = 40  # incidents in all, for a group to be tested
FEWEST = 5   # and in a period, a year later, for it to count
OWN_GOALS = "7.1"  # an AI pursuing its own goals against what people want: early/agents.py is about it


def by_chance(before, now):
    """The growth that would still fit both counts if each one could have come out a bit different (95%)."""
    wide = np.exp(1.96 * np.sqrt(1 / before + 1 / now))
    return now / before / wide - 1, now / before * wide - 1


def groups():
    """(short name, words, which incidents) for all of them, for each cause and for each kind."""
    yield "all", "All of them", lambda r: True
    for who, words in (("AI", "Caused by the AI system"), ("Human", "Caused by a person"), ("Other", "Another cause, or not clear")):
        yield who, words, lambda r, who=who: r["caused_by"] == who
    for k in read("kinds.csv"):
        yield k["kind"], k["name"], lambda r, kind=k["kind"]: r["kind"] == kind


def compare(record, year=2026):
    """One year against the one before: as a chart made today shows them, and at the same age."""
    today, last_year = record.last, years_on(record.last, -1)
    same_age, before, now = (whole_year(record, y, t) for y, t in ((year - 1, last_year), (year - 1, today), (year, today)))
    cut = day(ONE_VERSION)
    until_august = whole_year(record, year - 1, years_on(cut, -1)), whole_year(record, year, cut)
    in_the_chart = now / before - 1 if before else None
    fair = (now / same_age - 1, *by_chance(same_age, now)) if same_age and now else (None, None, None)
    return (same_age, before, now, in_the_chart, *fair, *until_august)


def month_by_month(rows, since="2025-01"):
    """What got in each month, how much of it the AI caused, and which version of the program sorted it."""
    months = sorted({r["entered"][:7] for r in rows if r["entered"][:7] >= since})
    versions = sorted({r["classified_by"] for r in rows} - {""})
    for month in months:
        came = [r for r in rows if r["entered"][:7] == month]
        yield (month, len(came), sum(r["caused_by"] == "AI" for r in came),
               *(sum(r["classified_by"] == v for r in came) for v in versions))


def tested():
    """For each cause and each kind, since 2024: how far the count was, and how far the two estimates of that day."""
    everything = aiid()
    for short, words, keep in groups():
        record, rows = aiid(keep), []
        if short == "all" or len(record.happened) < ENOUGH:
            continue
        for year, month in ((y, m) for y in range(2024, 2027) for m in range(1, 13)):
            first, after, today, later = period(year, month)
            if later <= record.last and (final := record.count(first, after, later)) >= FEWEST:
                own, shared = (expected(record, year, today, later, months=range(month - 11, month + 1), learn_from=curve)
                               for curve in (record, everything))
                rows.append([guess / final for guess in (record.count(first, after, today), own, shared)])
        if rows:
            yield (short, words, len(record.happened), len(rows), *(miss(guess) for guess in zip(*rows)))


def main():
    out = []
    print("                                      2025 then  2025 now  2026 now  in the chart  at the same age")
    for short, words, keep in groups():
        row = compare(aiid(keep))
        out.append((short, words, *(f"{v:.3f}" if isinstance(v, float) else "" if v is None else v for v in row)))
        same_age, before, now, chart, fair, low, high, august_before, august_now = row
        if now + before >= 40 or short == OWN_GOALS:
            print(f"  {short:5s} {words[:30]:30s} {same_age:7d} {before:9d} {now:9d}  "
                  + (f"{chart:+10.0%}  {fair:+10.0%} ({low:+.0%} to {high:+.0%})" if before else "")
                  + f"   until August {august_before} and {august_now}")
    write("kinds.csv", ("group", "name", "of_2025_on_21_december_2025", "of_2025_now", "of_2026_now", "growth_in_the_chart",
                        "growth_at_the_same_age", "low", "high", "of_2025_on_31_august_2025", "of_2026_on_31_august_2026"),
          out, RESULTS)

    rows = read("aiid.csv")
    months = list(month_by_month(rows))
    write("by_month.csv", ("month", "came_in", "caused_by_the_ai", "sorted_by_v2", "by_v2.1", "by_v2.2"), months, RESULTS)
    for words, chosen in (("June to August 2026", ("2026-06", "2026-07", "2026-08")), ("October 2026", ("2026-10",))):
        came, by_the_ai = (sum(m[k] for m in months if m[0] in chosen) for k in (1, 2))
        print(f"Of the {came} incidents that got in during {words}, the AI caused {by_the_ai / came:.0%}")

    print("\nAverage miss since 2024:                  as read  own curve  curve of all")
    trials = list(tested())
    for short, words, n, periods, plain, own, shared in trials:
        print(f"  {short:5s} {words[:30]:30s} {n:4d} {plain:7.0%} {own:9.0%} {shared:12.0%}")
    kinds = [t for t in trials if t[0] not in ("AI", "Human", "Other")]
    print(f"Of {len(kinds)} kinds, closer than the plain count: {sum(t[5] < t[4] for t in kinds)} with their own curve, "
          f"{sum(t[6] < t[4] for t in kinds)} with the curve of all")
    write("kinds_tested.csv", ("group", "name", "incidents", "periods", "miss_as_read", "miss_with_its_own_curve", "miss_with_the_curve_of_all"),
          [(*t[:4], *(f"{v:.3f}" for v in t[4:])) for t in trials], RESULTS)


if __name__ == "__main__":
    main()
