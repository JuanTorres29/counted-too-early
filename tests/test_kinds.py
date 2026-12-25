"""The groups must add up to the total, and nothing can be known before it happens."""
from early.agents import DATABASE, OWN_GOALS, PUBLISHED_BY_ITS_MAKER, half_known_after, incidents, known
from early.data import aiid, read
from early.kinds import by_chance, compare, groups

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


def test_what_is_known_has_already_happened():
    found = incidents()
    for (record, _), rows in found.items():
        if record == DATABASE:
            assert all(h <= k for h, k in rows)
    own, rest = found[DATABASE, "an AI after its own goals"], found[DATABASE, "all the others"]
    assert len(own) + len(rest) == ROWS["all"][2]
    assert len(own) == ROWS[OWN_GOALS][2]
    assert PUBLISHED_BY_ITS_MAKER <= {r["incident"] for r in read("aiid.csv") if r["kind"] == OWN_GOALS}


def test_how_many_were_known_and_after_how_long():
    rows = [("2026-01-01", "2026-01-11"), ("2026-02-01", "2026-07-01"), ("2026-06-30", "2026-06-30")]
    assert known(rows, "2026-06-30") == (2, 3)
    assert known(rows, "2026-01-05") == (0, 1)
    assert half_known_after(rows) == 10
