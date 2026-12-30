"""The incidents read one by one: all of them, with days in order, and the same as in the two sources they share."""
from early.agents import OWN_GOALS, PUBLISHED_BY_ITS_MAKER
from early.cases import WHO, told_after, when_it_knew
from early.data import read
from early.noticed import IN_THE_DATABASE

CASES = {c["incident"]: c for c in read("cases.csv")}


def in_order(first, then):
    """Two days, or two months if one of them is only a month."""
    size = min(len(first), len(then))
    return first[:size] <= then[:size]


def test_it_has_every_incident_of_the_year_in_which_an_ai_went_after_its_own_goals():
    assert len(CASES) == len(read("cases.csv"))
    assert set(CASES) == {r["incident"] for r in read("aiid.csv") if r["kind"] == OWN_GOALS and r["happened"][:4] == "2026"}


def test_the_days_are_in_order_and_the_words_are_known():
    for number, c in CASES.items():
        assert c["noticed_by"] in WHO and c["told_by"] in WHO and c["told_by"] != "unclear", number
        assert c["public"] and c["reports"], number
        assert c["that_day"] in ("", "or before") and (c["developer_knew"] or not c["that_day"]), number
        for k in ("happened", "noticed", "developer_knew"):
            assert len(c[k]) in (0, 7, 10), number
        if c["happened"] and c["noticed"]:
            assert in_order(c["happened"], c["noticed"]), number
        if c["noticed"]:
            assert in_order(c["noticed"], c["public"]), number
        if c["developer_knew"] and not c["that_day"]:
            assert in_order(c["happened"], c["developer_knew"]) and in_order(c["developer_knew"], c["public"]), number


def test_the_six_from_openai_have_the_days_of_its_own_list():
    told = {c["incident"] for c in CASES.values() if c["told_by"] == "developer"}
    assert told == PUBLISHED_BY_ITS_MAKER
    reports = {r["page"]: r for r in read("openai.csv")}
    for page, number in IN_THE_DATABASE.items():
        c, r = CASES[number], reports[page]
        assert (c["happened"], c["developer_knew"], c["that_day"], c["public"]) == (
            r["happened"], r["discovered"], r["that_day"], r["posted"]), number


def test_only_a_day_that_somebody_gives_makes_a_wait():
    assert told_after({"developer_knew": "2026-08-11", "that_day": "", "public": "2026-09-23"}) == 43
    assert told_after({"developer_knew": "2026-08-11", "that_day": "or before", "public": "2026-09-23"}) is None
    assert told_after({"developer_knew": "", "that_day": "", "public": "2026-09-23"}) is None
    assert when_it_knew({"developer_knew": "", "that_day": ""}).startswith("they do not say")
