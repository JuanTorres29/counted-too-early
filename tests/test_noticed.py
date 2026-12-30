"""The days that a developer gives for its own reports: in order, the same as in the database, and read right off the page."""
from early import data
from early.agents import PUBLISHED_BY_ITS_MAKER
from early.data import day, read
from early.noticed import IN_THE_DATABASE, between, waits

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


def test_a_missing_day_gives_no_wait():
    assert between("2026-01-01", "2026-01-31") == 30
    assert between("2026-01-01", "2026-01-01") == 0
    assert between("", "2026-01-31") is None and between("2026-01-01", "") is None


def test_reads_the_list_off_the_page(tmp_path, monkeypatch):
    """A page made up here, with its list inside a script and its quotes escaped, as the real one comes."""
    items = ('"items":[{"title":"A menu"}],"other":1,"items":['
             '{"href":"/reports/two-times/","reportDates":{"incidents":["2026-03-09","2026-03-02"],"discovered":["2026-03-10"],'
             '"firstPosted":"2026-04-01"},"filters":{"type":["reports"]}},'
             '{"href":"/reports/no-later-than/","reportDates":{"incidents":["2026-01-05"],"discovered":["2026-02-01"],'
             '"discoveredBy":true,"firstPosted":"2026-04-02"},"filters":{"type":["reports"]}},'
             '{"href":"/notices/not-a-report/","reportDates":{"firstPosted":"2026-04-03"},"filters":{"type":["notices"]}}]')
    page = tmp_path / "page.html"
    page.write_text("<script>push(\"{" + items.replace('"', '\\"') + "}\")</script>", encoding="utf-8")
    wrote = {}
    monkeypatch.setattr(data, "write", lambda name, header, rows: wrote.update({name: rows}))
    data.build_openai(page)
    assert wrote["openai.csv"] == [("2026-01-05", "2026-02-01", "or before", "2026-04-02", "no-later-than"),
                                   ("2026-03-02", "2026-03-10", "", "2026-04-01", "two-times")]
