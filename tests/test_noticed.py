"""The days that a developer gives for its own reports: in order, the same as in the database, and read right off the page."""
import pytest

from early import data
from early.agents import PUBLISHED_BY_ITS_MAKER
from early.data import day, read
from early.news import RESULTS
from early.noticed import IN_THE_DATABASE, between, waits, working_days

REPORTS = {r["page"]: r for r in read("openai.csv")}


def test_nothing_is_discovered_before_it_happens_or_told_before_it_is_discovered():
    assert len(REPORTS) == len(read("openai.csv"))
    for r in REPORTS.values():
        days = [day(r[k]) for k in ("happened", "discovered", "posted") if r[k]]
        assert days == sorted(days), r["page"]
        assert r["that_day"] in ("", "or before") and (r["discovered"] or not r["that_day"])


def test_the_database_has_the_same_days_for_the_six_it_took_from_there():
    assert set(IN_THE_DATABASE.values()) == PUBLISHED_BY_ITS_MAKER
    incidents = {r["incident"]: r for r in read("aiid.csv")}
    for page, number in IN_THE_DATABASE.items():
        assert incidents[number]["happened"] == REPORTS[page]["happened"], page
        assert incidents[number]["first_news"] == REPORTS[page]["posted"], page
    assert sum(to_enter is not None for *_, to_enter in waits()) == len(IN_THE_DATABASE)


def test_the_day_by_which_it_was_discovered_is_not_counted_as_the_day():
    limits = [r for r in REPORTS.values() if r["that_day"]]
    summary = {r["what"]: int(r["reports"]) for r in read("noticed_summary.csv", RESULTS)}
    whole = [r for r in REPORTS.values() if r["happened"] and r["discovered"] and r["posted"]]
    assert len(limits) == 3 and all(r in whole for r in limits)
    assert summary["to discover it, with the three days"] == summary["to tell it, with the three days"] == len(whole) - len(limits)


def test_a_missing_day_gives_no_wait():
    assert between("2026-01-01", "2026-01-31") == 30
    assert between("2026-01-01", "2026-01-01") == 0
    assert between("", "2026-01-31") is None and between("2026-01-01", "") is None
    assert working_days("", "2026-01-31") is None and working_days("2026-01-01", "") is None


def test_working_days_skip_the_weekends():
    assert working_days("2026-10-02", "2026-10-05") == 1  # from a Friday to a Monday
    assert working_days("2026-10-03", "2026-10-05") == 1  # from the Saturday to the same Monday
    assert working_days("2026-10-05", "2026-10-05") == 0
    assert working_days("2026-10-05", "2026-10-19") == 10


def test_reads_the_days_off_the_list_and_off_each_report(tmp_path, monkeypatch):
    """Pages made up here, with the list inside a script and its quotes escaped, as the real one comes."""
    items = ('"items":[{"title":"A menu"}],"other":1,"items":['
             '{"href":"/reports/two-times/","reportDates":{"incidents":["2026-03-09","2026-03-02"],"discovered":["2026-03-10"],'
             '"firstPosted":"2026-04-01"},"filters":{"type":["reports"]}},'
             '{"href":"/reports/no-later-than/","reportDates":{"incidents":["2026-01-05"],"discovered":["2026-02-01"],'
             '"discoveredBy":true,"firstPosted":"2026-04-02"},"filters":{"type":["reports"]}},'
             '{"href":"/reports/only-on-its-page/","reportDates":{"incidents":["2026-02-01"],"firstPosted":"2026-04-05"},'
             '"filters":{"type":["reports"]}},'
             '{"href":"/reports/nowhere/","reportDates":{"incidents":["2026-02-03"],"firstPosted":"2026-04-06"},'
             '"filters":{"type":["reports"]}},'
             '{"href":"/notices/not-a-report/","reportDates":{"firstPosted":"2026-04-03"},"filters":{"type":["notices"]}}]')
    page = tmp_path / "page.html"
    page.write_text("<script>push(\"{" + items.replace('"', '\\"') + "}\")</script>", encoding="utf-8")
    for name, line in {"two-times": "Discovered: Mar 10, 2026 (first); Mar 12, 2026 (second)", "no-later-than": "Discovered: By Feb 1, 2026",
                       "only-on-its-page": "Discovery: Mar 3, 2026", "nowhere": "First posted: Apr 6, 2026"}.items():
        (tmp_path / f"{name}.html").write_text(f"<p>{line}</p>", encoding="utf-8")
    wrote = {}
    monkeypatch.setattr(data, "write", lambda name, header, rows: wrote.update({name: rows}))
    data.build_openai(page, tmp_path)
    assert wrote["openai.csv"] == [("2026-01-05", "2026-02-01", "or before", "2026-04-02", "no-later-than"),
                                   ("2026-02-01", "2026-03-03", "", "2026-04-05", "only-on-its-page"),
                                   ("2026-02-03", "", "", "2026-04-06", "nowhere"),
                                   ("2026-03-02", "2026-03-10", "", "2026-04-01", "two-times")]

    (tmp_path / "two-times.html").write_text("<p>Discovered: Mar 11, 2026</p>", encoding="utf-8")
    with pytest.raises(ValueError, match="two-times"):
        data.build_openai(page, tmp_path)
