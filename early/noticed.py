"""When does a developer notice, and how long does it take to tell?

    python -m early.noticed

OpenAI keeps a list of its reports about models that did what nobody asked them to do. Most of them say
the day it happened, the day it was discovered and the day it was posted. A few only say by which day it
had been discovered, and those are left out of the counts. The list says what the company chose to tell
about itself, and it began on 16 September 2026: what had been discovered before could not be on it any
sooner.
"""
import datetime as dt
from statistics import median

from .data import day, read, write
from .news import RESULTS

# The incidents of the database that are known only because of this list: early/agents.py is about them.
IN_THE_DATABASE = {
    "accessing-and-changing-internal-systems-during-dashboard-research": "1784",
    "exposing-a-github-token-in-a-public-repository": "1802",
    "reaching-an-internal-eda-host-through-a-reference-tool": "1803",
    "searching-github-for-leaked-api-keys": "1804",
    "retrieving-server-secrets-and-bypassing-authorization-on-a-government-statistics-website": "1806",
    "using-a-funded-test-cryptocurrency-wallet-without-authorization": "1807",
}


def between(first, then):
    """Days from one date to the other, or None if one of them is missing or has only its month."""
    first, then = day(first), day(then)
    return None if first is None or then is None else then - first


def working_days(first, then):
    """Days from Monday to Friday after the first date and up to the other, holidays included."""
    if first and then:
        return sum(dt.date.fromordinal(n).weekday() < 5 for n in range(day(first) + 1, day(then) + 1))
    return None


def waits():
    """For each report: (page, days to discover it, days to tell it, days from there to the database)."""
    entered = {r["incident"]: r["entered"] for r in read("aiid.csv")}
    for r in read("openai.csv"):
        yield (r["page"], between(r["happened"], r["discovered"]), between(r["discovered"], r["posted"]),
               between(r["posted"], entered.get(IN_THE_DATABASE.get(r["page"], ""), "")))


def main():
    reports = read("openai.csv")
    rows = list(waits())
    worked = {r["page"]: working_days(r["discovered"], r["posted"]) for r in reports}
    limit = {r["page"]: r["that_day"] for r in reports}
    write("noticed.csv", ("page", "days_to_discover", "days_to_tell", "working_days_to_tell", "days_to_the_database", "discovered"),
          [["" if v is None else v for v in (*r[:3], worked[r[0]], r[3], limit[r[0]])] for r in rows], RESULTS)
    whole = [r for r in rows if not limit[r[0]] and r[1] is not None and r[2] is not None]
    began = min(r["posted"] for r in reports if r["posted"])
    told = {r["page"]: r for r in reports if r["discovered"] and r["posted"] and not r["that_day"]}
    before = [between(r["discovered"], r["posted"]) for r in told.values() if r["discovered"] < began]
    since = [between(r["discovered"], r["posted"]) for r in told.values() if r["discovered"] >= began]
    to_enter = [r[3] for r in rows if r[3] is not None]
    summary = [("to discover it, with the three days", len(whole), median(r[1] for r in whole), max(r[1] for r in whole)),
               ("to tell it, with the three days", len(whole), median(r[2] for r in whole), max(r[2] for r in whole)),
               ("to tell it, discovered before the list began", len(before), median(before), max(before)),
               ("to tell it, discovered since", len(since), median(since), max(since)),
               ("from there to the database", len(to_enter), median(to_enter), max(to_enter))]
    write("noticed_summary.csv", ("what", "reports", "median_days", "longest"), summary, RESULTS)
    print(f"{len(reports)} reports, the first ones posted on {began}. {len(whole)} have the three days")
    for what, n, half, longest in summary:
        print(f"  {what:46s} {n:2d} reports, median {half:5.1f} days, longest {longest}")
    unknown, untold = sum(r[1] for r in whole), sum(r[2] for r in whole)
    print(f"  of all the days that the {len(whole)} took, after the discovery: {untold / (unknown + untold):.0%}")
    quick = sum(worked[r["page"]] <= 12 for r in told.values() if r["discovered"] >= began)
    print(f"  of the {len(since)} discovered since, told in 12 working days or less: {quick}")


if __name__ == "__main__":
    main()
