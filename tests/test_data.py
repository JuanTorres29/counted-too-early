"""What the data must hold, and what must never be in them."""
import datetime as dt

from early.data import aiid, courts, day, read
from early.printed import bars, best_days


def test_only_dates_and_numbers():
    assert set(read("aiid.csv")[0]) == {"incident", "happened", "entered", "entered_from"}
    assert set(read("courts.csv")[0]) == {"read_on", "decided_on", "cases"}
    assert all(r["incident"].isdigit() and day(r["happened"]) and day(r["entered"]) for r in read("aiid.csv"))
    assert all(day(r["read_on"]) >= day(r["decided_on"]) and int(r["cases"]) > 0 for r in read("courts.csv"))


def test_the_printed_charts_come_out():
    """39 bars in three editions: 30 exact and nine off by one, in the same three years each time."""
    record, exact, gaps = aiid(), 0, set()
    for edition, chart in bars().items():
        first, last = dt.date(edition - 1, 12, 1).toordinal(), dt.date(edition, 4, 1).toordinal()
        off, days = best_days(record, chart, first, last)
        assert off == 3
        gap = days[0][1]
        exact += sum(g == 0 for g in gap.values())
        gaps.add(tuple(sorted((y, g) for y, g in gap.items() if g)))
    assert exact == 30
    assert gaps == {((2017, -1), (2019, 1), (2020, -1))}


def test_sharing_out_the_days_between_copies_keeps_every_case():
    record = courts()
    last = max(day(r["read_on"]) for r in read("courts.csv"))
    cases = sum(int(r["cases"]) for r in read("courts.csv") if day(r["read_on"]) == last)
    assert record.last == last
    assert abs(record.weight.sum() - cases) / cases < 0.03
