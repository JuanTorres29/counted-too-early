"""How late do we learn what AI agents do by themselves?

    python -m early.agents

Two records of 2026. In the AI Incident Database it is kind 7.1, an AI pursuing its own goals against
what people want. Rogue AI Tracker says of every incident whether the agent or a person started it. Both
give the day it happened. The day it was known is, in the first, the day it got into the database and, in
the second, the day of the first report about it anywhere.
"""
from statistics import median

from .data import day, read, write
from .news import RESULTS

OWN_GOALS = "7.1"
# These six are known only because OpenAI published them, on alignment.openai.com.
PUBLISHED_BY_ITS_MAKER = {"1784", "1802", "1803", "1804", "1806", "1807"}
READ_ON = ("2026-06-30", "2026-08-31", "2026-10-31")
HALF = "2026-07-01"

DATABASE, TRACKER = "AI Incident Database", "Rogue AI Tracker"


def incidents(year="2026"):
    """{(record, who did it): [(day it happened, day it was known)]}"""
    found = {}
    for r in read("aiid.csv"):
        if r["happened"][:4] == year:
            here = "an AI after its own goals" if r["kind"] == OWN_GOALS else "all the others"
            found.setdefault((DATABASE, here), []).append((r["happened"], r["entered"]))
            if r["kind"] == OWN_GOALS and r["incident"] not in PUBLISHED_BY_ITS_MAKER:
                found.setdefault((DATABASE, "the same, without the six from OpenAI"), []).append((r["happened"], r["entered"]))
    for r in read("rogue.csv"):
        if r["happened"][:4] == year:
            found.setdefault((TRACKER, "started by " + r["started_by"]), []).append((r["happened"], r["reported"]))
    return dict(sorted(found.items()))


def known(rows, on):
    """How many were known on that day, and how many had already happened."""
    return sum(k <= on for _, k in rows), sum(h <= on for h, _ in rows)


def half_known_after(rows):
    """Median days from the incident to the day it was known."""
    return median(max(0, day(k) - day(h)) for h, k in rows)


def main():
    counts, waits = [], []
    for (record, who), rows in incidents().items():
        line = []
        for on in READ_ON:
            counts.append((record, who, on, *known(rows, on)))
            line.append("{} of {}".format(*known(rows, on)))
        first = [r for r in rows if r[0] < HALF]
        second = [r for r in rows if r[0] >= HALF]
        for period, part in (("January to June", first), ("since July", second)):
            waits.append((record, who, period, len(part), half_known_after(part)))
        print(f"{record}, {who}: known by the end of June, August and October: {', '.join(line)}. "
              f"Half of them known after {half_known_after(first):.0f} days if they happened before July ({len(first)}), "
              f"{half_known_after(second):.0f} since then ({len(second)})")
    write("agents.csv", ("record", "incidents", "on", "known", "had_already_happened"), counts, RESULTS)
    write("agents_delay.csv", ("record", "incidents", "happened", "how_many", "median_days_until_known"), waits, RESULTS)


if __name__ == "__main__":
    main()
