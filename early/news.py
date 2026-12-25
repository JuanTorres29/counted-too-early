"""Two delays: until the first news about an incident, and until the database opens its record.

    python -m early.news

The first is short and the second is not. Abraham and others (2026, arXiv 2604.19914) correct the
counts of two kinds of incident with the first. `with_the_news_delay` is our version of that, written
from their description because the article comes without code, to put it beside the curve.
"""
import numpy as np

from .data import DATA, aiid, day, write

RESULTS = DATA.parent / "results"
SINCE = day("2021-01-01")  # like them: incidents since 2021, and no delay below zero or above five years
FIVE_YEARS = 1826
MOST = 5                   # no count is multiplied by more than this


def delays(record, until, today, before=None):
    """Sorted days from each incident to `until`, for those since 2021 that were on record on `today`."""
    keep = (record.entered <= today) & (record.happened >= SINCE)
    if before is not None:
        keep &= record.happened < before
    wait = (until - record.happened)[keep]
    return np.sort(wait[(wait >= 0) & (wait <= FIVE_YEARS)])


def with_the_news_delay(record, first, after, today):
    """The count of those days, corrected as if an incident got on record with its first news.

    Only the recent ones are scaled up: those younger than 95% of the delays."""
    wait = delays(record, record.news, today)
    age = (today - record.happened)[(record.entered <= today) & (record.happened >= first) & (record.happened < after)]
    share = np.where(age > np.quantile(wait, 0.95), 1.0, np.searchsorted(wait, age, side="right") / len(wait))
    return float((1 / np.maximum(share, 1 / MOST)).sum())


def main():
    record, rows = aiid(), []
    a_year_ago = record.last - 365
    for name, until in (("to the first news", record.news), ("to the record", record.entered)):
        wait = delays(record, until, record.last, a_year_ago)
        rows.append((name, len(wait), int(np.median(wait)), round(wait.mean()),
                     f"{np.mean(wait <= 122):.3f}", f"{np.mean(wait <= 365):.3f}"))
        print(f"{name:18s} {len(wait)} incidents: half within {np.median(wait):.0f} days, {wait.mean():.0f} on average, "
              f"{np.mean(wait <= 122):.0%} within four months, {np.mean(wait <= 365):.0%} within a year")
    write("two_delays.csv", ("delay", "incidents", "median_days", "mean_days", "within_4_months", "within_a_year"),
          rows, RESULTS)


if __name__ == "__main__":
    main()
