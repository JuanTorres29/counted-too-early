"""The weekly page: the same numbers as the study, no surprises at New Year, and no page at all if the backup looks wrong."""
import csv
import io
import json
import tarfile

import pytest

from early import live
from early.curve import OLD, age_of_arrivals
from early.data import created, day, iso, read

READ_ON = day("2026-12-21")
ROWS = read("aiid.csv")
KINDS = {r["kind"]: r["name"] for r in read("kinds.csv")}


def later(weeks):
    """The database some weeks on, if the last year of arrivals came again."""
    ahead = [{**r, "happened": iso(day(r["happened"]) + 364), "entered": iso(day(r["entered"]) + 364),
              "first_news": r["first_news"] and iso(day(r["first_news"]) + 364)}
             for r in ROWS if day(r["entered"]) > READ_ON - 364]
    today = READ_ON + 7 * weeks
    return ROWS + [r for r in ahead if day(r["entered"]) <= today], today


def test_says_the_same_as_the_study():
    p = live.picture(ROWS, KINDS, READ_ON)
    assert (p["first"], p["last"]) == ("2025-12-01", "2026-11-30")
    assert p["on_record"] == sum(p["first"] <= r["happened"] <= p["last"] for r in ROWS) == 408
    summary = {r["method"]: r["average_miss"] for r in read("backtest_summary.csv", live.RESULTS) if r["periods"] == "since 2024"}
    assert {k: f"{v:.3f}" for k, v in p["miss"].items()} == summary
    truth = {r["period_end"]: (float(r["as_read"]), float(r["curve"]), float(r["a_year_later"]))
             for r in read("backtest.csv", live.RESULTS)}
    for end, seen, guess, then in p["track"]:
        if then is not None:
            assert (seen, then) == (truth[end][0], truth[end][2])
            assert abs(guess - truth[end][1]) <= 0.55  # the page rounds to whole incidents, the study to one decimal
    everything = next(g for g in p["groups"] if g["group"] == "all")
    assert (everything["now"], everything["before_at_this_age"], everything["before"]) == (
        p["on_record"], p["before_at_this_age"], p["before_now"])


def test_says_when_not_to_trust_the_estimate():
    p = live.picture(ROWS, KINDS, READ_ON)
    bad, good = p["by_age"]
    assert p["age"] == [64, 18] and p["age"][0] <= p["old"]
    assert (bad["periods"], bad["worse_than_nothing"]) == (18, 14) and bad["curve"] > 2 * bad["as_read"]
    assert (good["periods"], good["worse_than_nothing"]) == (28, 0) and good["worst"] < 0.15
    # Seven hundred incidents of three years ago come in during the last ten months.
    old = [{**r, "happened": iso(READ_ON - 1100 - i % 60), "entered": iso(READ_ON - i % 300)} for i, r in enumerate(ROWS[:700])]
    assert age_of_arrivals(live.record_of(ROWS + old, READ_ON), READ_ON) > OLD


def test_a_month_waits_two_weeks():
    assert [iso(d) for d in live.last_months(day("2027-01-11"))] == ["2025-12-01", "2026-12-01"]
    assert [iso(d) for d in live.last_months(day("2027-01-18"))] == ["2026-01-01", "2027-01-01"]


@pytest.mark.parametrize("weeks", [1, 2, 4, 5, 9, 14, 27, 40, 52, 55])
def test_goes_on_after_new_year(weeks):
    rows, today = later(weeks)
    p = live.picture(rows, KINDS, today)
    assert json.loads(json.dumps(p))["read_on"] == iso(today)
    assert p["low"] <= p["expected"] <= p["high"] and p["on_record"] <= p["expected"]
    assert len(p["months"]) == live.MONTHS and p["months"][-1][0] == iso(today)[:7]
    assert all(0 < share <= 1 for _, _, share in p["months"])
    assert len([t for t in p["track"] if t[3] is not None]) >= 22
    due = [f for f in p["forecasts"] if day(f["on"]) - 4 <= today]
    assert all(f["shown"] is not None for f in due) and all(f["shown"] is None for f in p["forecasts"] if f not in due)


def test_stops_if_the_backup_looks_wrong():
    line = {"read_on": iso(READ_ON - 7), "incidents": str(len(ROWS) - 15)}
    assert live.problems(ROWS, READ_ON, [line], READ_ON + 1) == []
    assert live.problems(ROWS, READ_ON, [], READ_ON + 1) == []
    assert "the last backup is from" in live.problems(ROWS, READ_ON, [line], READ_ON + 30)[0]
    assert "older than" in live.problems(ROWS, READ_ON, [{**line, "read_on": iso(READ_ON + 7)}], READ_ON + 8)[0]
    assert "+1000 incidents" in live.problems(ROWS, READ_ON, [{**line, "incidents": str(len(ROWS) - 1000)}], READ_ON)[0]
    lost = live.problems(ROWS[:-100], READ_ON, [line], READ_ON)
    assert len(lost) == 2 and "the study has" in lost[0]
    assert "have no kind" in live.problems([{**r, "kind": ""} for r in ROWS], READ_ON, [line], READ_ON)[0]


def test_reads_a_backup(tmp_path):
    stamp = "6a4b5c6d" + "0" * 16
    files = {
        "incidents.csv": [("_id", "incident_id", "date", "reports"),
                          (f"ObjectId({stamp})", "1900", "2026-06-01", "[7,8]"), (f"ObjectId({stamp})", "1901", "", "[8]")],
        "reports.csv": [("report_number", "date_published", "text"), ("7", "2026-06-05T00:00:00.000Z", "a, b"), ("8", "2026-06-03", "")],
        "classifications_MIT.csv": [("Incident ID", "Risk Subdomain", "Entity"), ("1900", "7.1. AI pursuing its own goals", "AI")],
        "submissions.csv": [("x",)],
    }
    path = tmp_path / "backup-20270104100000.tar.bz2"
    with tarfile.open(path, "w:bz2") as tar:
        for name, rows in files.items():
            text = io.StringIO()
            csv.writer(text).writerows(rows)
            member = tarfile.TarInfo(f"mongodump_full_snapshot/{name}")
            member.size = len(text.getvalue().encode())
            tar.addfile(member, io.BytesIO(text.getvalue().encode()))
    rows, kinds = live.open_backup(path)
    assert iso(live.date_of(path)) == "2027-01-04"
    assert kinds == {"7.1": "AI pursuing its own goals"}
    assert rows == [{"incident": 1900, "happened": "2026-06-01", "first_news": "2026-06-03", "caused_by": "AI",
                     "kind": "7.1", "entered": created(stamp).isoformat()}]
