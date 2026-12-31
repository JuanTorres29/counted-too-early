"""The incidents read one by one: all of them, with days in order, and the same as in the two sources they share."""
from early.agents import OWN_GOALS, PUBLISHED_BY_ITS_MAKER
from early.cases import WHO, found_out_after, next_to_the_ledger, on_record, told_after, when_it_knew
from early.data import read
from early.noticed import IN_THE_DATABASE

CASES = {c["incident"]: c for c in read("cases.csv")}
TOLD_BEFORE = {"1802": "2026-07-20"}  # in a post about models that work for days, without the public repository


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
        assert c["public"] and c["developer"] and c["what"], number
        assert c["that_day"] in ("", "or before") and (c["developer_knew"] or not c["that_day"]), number
        for k in ("happened", "noticed", "developer_knew"):
            assert len(c[k]) in (0, 7, 10), number
        if c["happened"] and c["noticed"]:
            assert in_order(c["happened"], c["noticed"]), number
        if c["noticed"]:
            assert in_order(c["noticed"], c["public"]), number
        if c["developer_knew"] and not c["that_day"]:
            assert in_order(c["happened"], c["developer_knew"]), number
    assert [n for n, c in CASES.items() if (told_after(c) or 0) < 0] == ["1604"]     # the only one that the public knew first


def test_the_six_from_openai_have_the_days_of_its_own_list():
    told = {c["incident"] for c in CASES.values() if c["told_by"] == "developer"}
    assert told == PUBLISHED_BY_ITS_MAKER
    reports = {r["page"]: r for r in read("openai.csv")}
    for page, number in IN_THE_DATABASE.items():
        c, r = CASES[number], reports[page]
        assert (c["happened"], c["developer_knew"], c["that_day"]) == (r["happened"], r["discovered"], r["that_day"]), number
        assert c["public"] == TOLD_BEFORE.get(number, r["posted"]) <= r["posted"], number


def test_the_one_that_openai_told_before_its_list_has_the_day_of_the_second_record():
    tracker = {r["page"]: r["reported"] for r in read("rogue.csv")}
    assert TOLD_BEFORE == {"1802": tracker["openai-s-model-obfuscated-an-authentication-token-to"]}


def test_how_long_the_developer_took_to_find_out():
    days = {number: found_out_after(c) for number, c in CASES.items()}
    assert {n: d for n, d in days.items() if d is not None} == {
        "1604": 11, "1633": 9, "1707": 54, "1751": 72, "1802": 0, "1803": 0, "1804": 10, "1806": 57, "1807": 91}
    assert found_out_after({"happened": "2026-05", "that_day": "", "developer_knew": "2026-08-11"}) is None


def test_the_days_are_the_ones_of_the_other_record():
    assert {r["incident"] for r in read("manifold.csv")} == set(CASES) - {"1710", "1800"}      # those are part of others there
    apart = next_to_the_ledger(CASES.values())
    assert len(apart) == 8 and {n: d for n, d in apart.items() if d} == {"1604": 1}


def test_the_two_records_are_paired_and_counted_once():
    ours, theirs = {r["incident"]: r for r in read("tracker.csv")}, {r["page"]: r for r in read("rogue.csv")}
    assert set(ours) == set(CASES) and [n for n, r in ours.items() if not r["page"]] == ["1774", "1800", "1803"]
    there = {n: r for n, r in ours.items() if r["page"]}
    assert len({r["page"] for r in there.values()}) == 16
    assert [n for n, r in there.items() if r["page"] not in theirs] == ["1642"]                 # without a day for the event
    dated = {n: theirs[r["page"]] for n, r in there.items() if r["page"] in theirs}
    assert all(there[n]["reported"] == r["reported"] for n, r in dated.items())
    assert [n for n, r in dated.items() if r["started_by"] != "the agent"] == ["1649"]          # they say that a person did
    assert on_record() == 49


def test_where_the_two_records_differ_ours_has_the_earlier_day():
    ours, theirs = {r["incident"]: r for r in read("tracker.csv") if r["page"]}, {r["page"]: r for r in read("rogue.csv")}
    public = {n: r["reported"] for n, r in ours.items() if r["reported"] != CASES[n]["public"]}
    assert public == {"1642": "2026-08-10", "1649": "2026-08-14", "1710": "2026-09-30"}
    began = {n: theirs[r["page"]]["happened"] for n, r in ours.items() if r["page"] in theirs}
    began = {n: d for n, d in began.items() if d != CASES[n]["happened"]}
    assert began == {"1633": "2026-07-28", "1649": "2026-07-31", "1797": "2026-05-11"}          # of 1649 both have the month
    assert all(CASES[n]["public"] < d for n, d in public.items()) and all(CASES[n]["happened"] < d for n, d in began.items())


def test_only_a_day_that_somebody_gives_makes_a_wait():
    assert told_after({"developer_knew": "2026-08-11", "that_day": "", "public": "2026-09-23"}) == 43
    assert told_after({"developer_knew": "2026-08-11", "that_day": "or before", "public": "2026-09-23"}) is None
    assert told_after({"developer_knew": "", "that_day": "", "public": "2026-09-23"}) is None
    assert when_it_knew({"developer_knew": "", "that_day": ""}).startswith("they do not say")
