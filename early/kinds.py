"""What is behind the total: the same comparison, by who caused the incident and by kind of risk.

    python -m early.kinds

MIT's AI Incident Tracker sorts every incident of the database with a program, and draws the count of
each year. Here each group is read at the same age: what was on record of 2025 on 21 December 2025,
beside what is on record of 2026 today.
"""
import numpy as np

from .data import aiid, day, read, write
from .news import RESULTS
from .now import years_on
from .printed import whole_year

# Until then one version of the program sorted everything. It changed twice in the autumn of 2026.
ONE_VERSION = "2026-08-31"

# An AI after its own goals: these six are known only because OpenAI published them (alignment.openai.com).
OWN_GOALS = "7.1"
PUBLISHED_BY_ITS_MAKER = {"1784", "1802", "1803", "1804", "1806", "1807"}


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


def waits(rows):
    """Median days from the incident to the first news, and to the record."""
    return (float(np.median([day(r["first_news"]) - day(r["happened"]) for r in rows if r["first_news"]])),
            float(np.median([day(r["entered"]) - day(r["happened"]) for r in rows])))


def on_record(rows, on):
    """How many of them were on record on that day, and how many had already happened by then."""
    return sum(r["entered"] <= on for r in rows), sum(r["happened"] <= on for r in rows)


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

    this_year = [r for r in rows if r["happened"] >= "2026-01-01"]
    own = [r for r in this_year if r["kind"] == OWN_GOALS]
    out = []
    for words, rows in (("an AI after its own goals", own),
                        ("without the six that OpenAI published", [r for r in own if r["incident"] not in PUBLISHED_BY_ITS_MAKER]),
                        ("the rest of 2026", [r for r in this_year if r["kind"] != OWN_GOALS])):
        to_news, to_record = waits(rows)
        shown, happened = on_record(rows, ONE_VERSION)
        out.append((words, len(rows), round(to_news), round(to_record), shown, happened))
        print(f"{words}: {len(rows)} incidents, half of them after {to_news:.0f} days in the news and after {to_record:.0f} "
              f"on record. On 31 August the record had {shown} of the {happened} that had already happened")
    write("own_goals.csv", ("incidents_of_2026", "how_many", "median_days_to_the_news", "median_days_to_the_record",
                            "on_record_on_31_august", "had_happened_by_then"), out, RESULTS)


if __name__ == "__main__":
    main()
