"""What did the developer know, and when?

    python -m early.cases

The incidents of 2026 in which an AI went after its own goals, one by one: who noticed first, on which day
the developer of the model knew, and who told the public. data/cases.csv has what the reports in the AI
Incident Database say, or others if those do not give a day, and data/README.md the rules with which they
were read. A day that nobody gives is empty there, and it counts here as an answer.
"""
from collections import Counter
from statistics import median

from .data import read, write
from .news import RESULTS
from .noticed import between

WHO = {
    "developer": "the developer of the model",
    "affected": "those who suffered it",
    "operator": "those who were running the agent",
    "outsider": "somebody else",
    "unclear": "not clear",
}


def when_it_knew(case):
    """What the reports say about the day on which the developer knew."""
    if not case["developer_knew"]:
        return "they do not say when, or whether it knew"
    return "they only show that it knew by some day" if case["that_day"] else "they give the day"


def found_out_after(case):
    """Days from the first one of the incident until the developer knew, or None if no report gives the second."""
    return None if case["that_day"] else between(case["happened"], case["developer_knew"])


def told_after(case):
    """Days from the one on which the developer knew until it was public, or None if no report gives the first."""
    return None if case["that_day"] else between(case["developer_knew"], case["public"])


def next_to_the_ledger(cases):
    """Days between our day and the one in Manifold's ledger, for each incident in which both give the same thing.

    Theirs is the day on which whoever was running the agent found out. It is the same thing as ours only if that
    was the developer of the model, and data/manifold.csv has a note where it was not.
    """
    ours = {c["incident"]: c["developer_knew"] for c in cases}
    return {r["incident"]: between(r["found_out"], ours[r["incident"]]) for r in read("manifold.csv")
            if r["found_out"] and not r["note"] and ours[r["incident"]]}


def on_record(year="2026"):
    """How many incidents of a year the two records have, counting once those that are in both.

    From the tracker, the ones that an agent started and that have a day for the event, so there may be more.
    data/tracker.csv says which of them are ours.
    """
    there = {r["page"] for r in read("rogue.csv") if r["started_by"] == "the agent" and r["happened"][:4] == year}
    return len(there) + sum(r["page"] not in there for r in read("tracker.csv"))


def main():
    cases = read("cases.csv")
    knew = Counter(map(when_it_knew, cases))
    noticed, told = (Counter(c[k] for c in cases) for k in ("noticed_by", "told_by"))
    write("cases_knew.csv", ("the_reports", "incidents"), knew.most_common(), RESULTS)
    write("cases_who.csv", ("who", "noticed_first", "told_first"),
          [(name, noticed[who], told[who]) for who, name in WHO.items()], RESULTS)
    until = lambda wait: sorted(d for d in map(wait, cases) if d is not None)
    print(f"{len(cases)} incidents, of the {on_record()} of 2026 that the two records have. About the day on which the developer knew:")
    for what, n in knew.most_common():
        print(f"  {what:44s} {n:2d}")
    print("Who was the first to notice, and the first to tell:")
    for who, name in WHO.items():
        print(f"  {name:44s} {noticed[who]:2d} {told[who]:2d}")
    for name, days in (("the first day until it knew", until(found_out_after)), ("the day it knew until it was public", until(told_after))):
        print(f"From {name}: {days}, median {median(days)}")
    apart = next_to_the_ledger(cases)
    print(f"Next to Manifold's ledger: of the {len(apart)} days that can be compared, {sum(d == 0 for d in apart.values())} are the same")


if __name__ == "__main__":
    main()
