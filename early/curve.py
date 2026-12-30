"""How complete a count is, by the age of the events in it.

The method is an old one. Epidemiologists used it to read AIDS diagnoses before all the reports
were in, and insurers use it every quarter to set money aside for accidents nobody has claimed
for yet. Take every event that was on record when it was d days old, and ask what part of them
arrived that very day. Chain those parts together and you know how much of the final count is in
on day 7, 90 or 365. Divide what you see by that.
"""
import datetime as dt

import numpy as np

LONGEST = 2190  # six years: what arrives later than that is left out of every forecast
WINDOW = 365    # learn from the arrivals of the last year only, because the pace of the editors changes
OLD = 365       # with half of those arrivals older than this, the editors are filling in old years


def arrival_curve(record, today, window=WINDOW, longest=LONGEST):
    """share[d]: part of the events on record at `longest` days old that were already there at d days old."""
    since = today - window
    seen = record.entered <= today
    happened, entered, weight = record.happened[seen], record.entered[seen], record.weight[seen]
    delay = np.maximum(entered - happened, 0)
    new = entered > since
    part = np.zeros(longest + 1)
    for d in np.unique(delay[new & (delay > 0) & (delay <= longest)]):
        turned_d = (happened + d > since) & (happened + d <= today)
        arrived = weight[new & (delay == d)].sum()
        present = weight[turned_d & (delay <= d)].sum()
        part[d] = min(arrived / present, 0.99)
    later = np.cumsum(np.log1p(-part)[::-1])[::-1]
    return np.exp(np.append(later[1:], 0.0))


def age_of_arrivals(record, today, window=WINDOW):
    """How old, in days, was half of what came in over the year that the curve learns from.

    Over OLD, the pace the curve has learned is the one of filling in old years, and it will stop."""
    came = (record.entered > today - window) & (record.entered <= today)
    return int(np.median(np.maximum(record.entered - record.happened, 0)[came]))


def month_start(year, month):
    """First day of a month; month 13 is January of the next year, month 0 December of the one before."""
    return dt.date(year + (month - 1) // 12, (month - 1) % 12 + 1, 1).toordinal()


def growth(share, first, after, today, later):
    """By how much the count of the events of those days will have grown on `later`, given the curve.

    Days still to come are taken to be like the days of the same month that already went by."""
    days, longest = np.arange(first, after), len(share) - 1
    now = share[np.minimum(today - days[days <= today], longest)].sum()
    then = share[np.minimum(later - days[days <= later], longest)].sum()
    return then / now


def expected(record, year, today, later, months=range(1, 13), window=WINDOW, learn_from=None):
    """What the record will show on `later` for those months, judged from what it shows on `today`.

    The curve is its own, or the one of a larger record that it is a part of.
    Each month is scaled up by its own age. The last three are scaled up together: a month that has
    just started holds a handful of events, too few to multiply by six on their own."""
    share = arrival_curve(learn_from or record, today, window)
    begun = [m for m in months if month_start(year, m) <= today]
    total = 0.0
    for block in [[m] for m in begun[:-3]] + [begun[-3:]]:
        first, after = month_start(year, block[0]), month_start(year, block[-1] + 1)
        total += record.count(first, after, today) * growth(share, first, after, today, later)
    return total
