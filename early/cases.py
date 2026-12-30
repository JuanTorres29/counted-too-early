"""What did the developer know, and when?

    python -m early.cases

The incidents of 2026 in which an AI went after its own goals, one by one: who noticed first, on which day
the developer of the model knew, and who told the public. data/cases.csv has what the reports in the AI
Incident Database say, and data/README.md the rules with which they were read. A day that no report gives
is empty there, and it counts here as an answer.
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


def main():
    cases = read("cases.csv")
    knew = Counter(map(when_it_knew, cases))
    noticed, told = (Counter(c[k] for c in cases) for k in ("noticed_by", "told_by"))
    write("cases_knew.csv", ("the_reports", "incidents"), knew.most_common(), RESULTS)
    write("cases_who.csv", ("who", "noticed_first", "told_first"),
          [(name, noticed[who], told[who]) for who, name in WHO.items()], RESULTS)
    until = lambda wait: sorted(d for d in map(wait, cases) if d is not None)
    print(f"{len(cases)} incidents. About the day on which the developer knew:")
    for what, n in knew.most_common():
        print(f"  {what:44s} {n:2d}")
    print("Who was the first to notice, and the first to tell:")
    for who, name in WHO.items():
        print(f"  {name:44s} {noticed[who]:2d} {told[who]:2d}")
    for name, days in (("the first day until it knew", until(found_out_after)), ("the day it knew until it was public", until(told_after))):
        print(f"From {name}: {days}, median {median(days)}")


if __name__ == "__main__":
    main()
