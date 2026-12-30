"""Would the correction have worked? Every past month, using only what was on record that day.

    python -m early.backtest

Four weeks after a twelve-month period closes, which is when the AI Index reads the database,
four numbers are written down as a guess of what the record will show one year later:
the count as it is; the count corrected with the delay of the news, as others have done; the count
times last year's growth; and the count divided by the curve.

The last table says when not to trust the curve: when half of what came in over the year it learns
from was more than a year old. That rule was written after seeing these results.
"""
from .curve import OLD, age_of_arrivals, expected, month_start
from .data import aiid, iso, write
from .news import RESULTS, with_the_news_delay
WAIT, YEAR = 28, 365


def period(year, month, wait=WAIT, ahead=YEAR):
    """The twelve months that end with that one: (first day, day after the last, day of the reading, day of the check)."""
    first, after = month_start(year, month - 11), month_start(year, month + 1)
    return first, after, after - 1 + wait, after - 1 + wait + ahead


def twelve_months(record, year, month, wait=WAIT, ahead=YEAR):
    """The period that ends with that month: read `wait` days later, guess, and look `ahead` days on."""
    first, after, today, later = period(year, month, wait, ahead)
    if later > record.last:
        return None
    seen = record.count(first, after, today)
    earlier = month_start(year - 1, month - 11), month_start(year - 1, month + 1)
    grew = record.count(*earlier, later - YEAR) / max(1.0, record.count(*earlier, today - YEAR))
    curve = expected(record, year, today, later, months=range(month - 11, month + 1))
    return dict(period_end=iso(after - 1), read_on=iso(today), as_read=seen,
                news_delay=with_the_news_delay(record, first, after, today), last_years_growth=seen * grew,
                curve=curve, a_year_later=record.count(first, after, later),
                age_of_arrivals=age_of_arrivals(record, today))


METHODS = ("as_read", "news_delay", "last_years_growth", "curve")


def ratios(rows, method):
    """Each guess, divided by what the record showed later."""
    return [r[method] / r["a_year_later"] for r in rows]


def miss(ratio):
    """Average distance to the later count, whatever its sign, as a part of that count."""
    return sum(abs(r - 1) for r in ratio) / len(ratio)


def sorted_by_age(rows):
    """The periods with half of the arrivals more than a year old, and all the others."""
    return [r for r in rows if r["age_of_arrivals"] > OLD], [r for r in rows if r["age_of_arrivals"] <= OLD]


def how_it_went(rows):
    """For some periods: how many, in how many the curve did worse than nothing, and how far each one was."""
    curve, plain = ratios(rows, "curve"), ratios(rows, "as_read")
    return {"periods": len(rows), "first": min(r["period_end"] for r in rows), "last": max(r["period_end"] for r in rows),
            "worse_than_nothing": int(sum(abs(c - 1) > abs(p - 1) for c, p in zip(curve, plain))),
            "curve": miss(curve), "worst": max(abs(c - 1) for c in curve), "as_read": miss(plain),
            "news_delay": miss(ratios(rows, "news_delay")), "last_years_growth": miss(ratios(rows, "last_years_growth"))}


def main():
    record = aiid()
    rows = [r for y in range(2022, 2027) for m in range(1, 13) if (r := twelve_months(record, y, m))]
    write("backtest.csv", rows[0], [[round(v, 1) if isinstance(v, float) else v for v in r.values()] for r in rows], RESULTS)
    spans = {"periods ending in 2022": lambda y: y == "2022", "in 2023": lambda y: y == "2023",
             "since 2024": lambda y: y >= "2024"}
    out = []
    for name, keep in spans.items():
        part = [r for r in rows if keep(r["period_end"][:4])]
        for method in METHODS:
            e = ratios(part, method)
            mean, worst = sum(e) / len(e) - 1, max(e, key=lambda r: abs(r - 1)) - 1
            out.append((name, len(part), method, f"{miss(e):.3f}", f"{mean:.3f}", f"{worst:.3f}"))
            print(f"{name:24s} n={len(part):2d} {method:18s} average miss {miss(e):5.0%}  "
                  f"with its sign {mean:+5.0%}  worst {worst:+5.0%}")
    write("backtest_summary.csv", ("periods", "n", "method", "average_miss", "with_its_sign", "worst"), out, RESULTS)
    print("\nHalf of the arrivals of the year before were")
    out = []
    for name, part in zip(("more than a year old", "newer than that"), sorted_by_age(rows)):
        h = how_it_went(part)
        out.append([name] + [f"{v:.3f}" if isinstance(v, float) else v for v in h.values()])
        print(f"{name:22s} {h['periods']} periods, {h['first']} to {h['last']}: the curve did worse than nothing in "
              f"{h['worse_than_nothing']}, missed by {h['curve']:.0%} (at worst {h['worst']:.0%}), and the plain count by {h['as_read']:.0%}")
    write("when_not_to_trust_it.csv", ["half_of_the_arrivals", *h], out, RESULTS)
    print("\nWhole years, read on 28 January")
    for y in range(2022, 2025):
        r = twelve_months(record, y, 12)
        print(f"{y}: as read {r['as_read']:.0f}, last year's growth {r['last_years_growth']:.0f}, "
              f"curve {r['curve']:.0f}, a year later {r['a_year_later']:.0f}")


if __name__ == "__main__":
    main()
