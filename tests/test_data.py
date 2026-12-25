"""What the data must hold, and what must never be in them."""
import datetime as dt

from early.courts import at_age, climb
from early.curve import month_start
from early.data import aiid, court_copies, day, read
from early.printed import backups, bars, best_days, got_in_on_time, whole_year


def test_only_dates_numbers_and_classes():
    assert set(read("aiid.csv")[0]) == {"incident", "happened", "first_news", "entered", "entered_from", "caused_by",
                                        "kind", "classified_by"}
    assert set(read("aiid_backups.csv")[0]) == {"read_on", "year", "incidents"}
    assert set(read("aiid_first_seen.csv")[0]) == {"incident", "not_yet_on", "there_on"}
    assert set(read("courts.csv")[0]) == {"read_on", "decided_on", "cases"}
    assert set(read("rogue.csv")[0]) == {"happened", "reported", "started_by", "page"}
    assert {r["started_by"] for r in read("rogue.csv")} == {"the agent", "a person"}
    assert all(r["incident"].isdigit() and day(r["happened"]) and day(r["entered"]) for r in read("aiid.csv"))
    kinds = {r["kind"] for r in read("kinds.csv")}
    assert all(r["caused_by"] in ("AI", "Human", "Other") and r["kind"] in kinds for r in read("aiid.csv"))
    assert all(day(r["read_on"]) >= day(r["decided_on"]) and int(r["cases"]) > 0 for r in read("courts.csv"))


def test_the_printed_charts_come_out():
    """39 bars in three editions, and the same two are off by one each time: the editors have since
    moved incident 76 from 2020 to 2019."""
    record, exact, gaps = aiid(), 0, set()
    for edition, chart in bars().items():
        first, last = dt.date(edition - 1, 12, 1).toordinal(), dt.date(edition, 4, 1).toordinal()
        off, days = best_days(record, chart, first, last)
        assert off == 2
        gap = days[0][1]
        exact += sum(g == 0 for g in gap.values())
        gaps.add(tuple(sorted((y, g) for y, g in gap.items() if g)))
    assert exact == 33
    assert gaps == {((2019, 1), (2020, -1))}


def test_two_real_backups_show_the_printed_charts():
    """Nothing rebuilt here: the backups of those two weeks hold the 27 bars of the last two editions."""
    for edition, read_on in ((2025, "2025-02-10"), (2026, "2026-01-26")):
        shown = backups()[read_on]
        assert {y: shown[y] for y in bars()[edition]} == bars()[edition]


def test_every_day_of_entry_agrees_with_the_real_backups():
    """Each incident got in between the last backup without it and the first one with it."""
    agree, incidents = got_in_on_time()
    assert agree == incidents == 1341


def test_the_rebuilt_counts_follow_the_real_backups():
    record = aiid()
    assert len(backups()) == 66
    for read_on, shown in backups().items():
        rebuilt = sum(whole_year(record, y, day(read_on)) for y in shown)
        assert abs(rebuilt - sum(shown.values())) <= 3, read_on


def test_the_age_of_a_quarter_is_read_between_two_copies():
    points = [(0, 0), (10, 20), (30, 60), (50, 60)]
    assert at_age(points, 10) == 20
    assert at_age(points, 25) == 50
    assert at_age(points, 40) == 60
    assert at_age(points, 51) is None
    copies = court_copies()
    in_the_file = sum(int(r["cases"]) for r in read("courts.csv") if day(r["read_on"]) == max(copies)
                      and month_start(2026, 7) <= day(r["decided_on"]) < month_start(2026, 10))
    assert climb(copies, 2026, 7)[-1] == (max(copies) - month_start(2026, 7), in_the_file)
