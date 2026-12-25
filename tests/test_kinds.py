"""The groups must add up to the total, and the ranges must behave."""
from early.data import aiid, read
from early.kinds import by_chance, compare, groups, on_record

ROWS = {short: compare(aiid(keep)) for short, _, keep in groups()}
KINDS = [r["kind"] for r in read("kinds.csv")]


def test_causes_and_kinds_add_up_to_the_total():
    for column in (0, 1, 2, 7, 8):
        assert ROWS["all"][column] == sum(ROWS[who][column] for who in ("AI", "Human", "Other"))
        assert ROWS["all"][column] == sum(ROWS[kind][column] for kind in KINDS)


def test_the_range_holds_the_growth_and_closes_with_more_incidents():
    for before, now in ((8, 31), (97, 154), (235, 220)):
        low, high = by_chance(before, now)
        assert low < now / before - 1 < high
    assert by_chance(1000, 1000)[1] < by_chance(10, 10)[1]
    assert by_chance(50, 50)[0] < 0 < by_chance(50, 50)[1]


def test_what_was_on_record_had_already_happened():
    shown, happened = on_record([r for r in read("aiid.csv") if r["happened"] >= "2026-01-01"], "2026-08-31")
    assert 0 < shown < happened
