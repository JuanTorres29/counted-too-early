"""The page with the incidents one by one: every day has the words that give it, and nothing gets lost on the way."""
import re
from html import unescape
from urllib.parse import unquote

from early.cases import found_out_after, told_after
from early.data import DATA, read
from early.knew import at, line, months, page, say, straight_to

CASES = read("cases.csv")
WORDS = read("cases_words.csv")
DAYS = ("happened", "noticed", "developer_knew", "public")
TEXT = page(CASES, WORDS)


def test_every_day_has_a_report_that_gives_it():
    given = {(w["incident"], w["day"]) for w in WORDS}
    for c in CASES:
        for d in DAYS:
            assert not c[d] or (c["incident"], d) in given, (c["incident"], d)
    assert {w["incident"] for w in WORDS} == {c["incident"] for c in CASES}


def test_the_notes_name_the_incidents_without_the_day_they_happened():
    missing = [c["incident"] for c in CASES if not c["happened"]]
    notes = " ".join((DATA / "README.md").read_text(encoding="utf-8").split())
    assert f"Two incidents have no such day ({' and '.join(missing)})" in notes and len(missing) == 2


def test_the_quotes_are_short_and_say_where_they_are():
    for w in WORDS:
        assert w["day"] in DAYS and w["address"].startswith("https://"), w
        assert len(w["words"].split()) <= 30, w
        assert w["words"] or w["day"] == "public", w       # only the day of a report can speak for itself


def test_each_link_goes_to_the_words():
    links = [unescape(a) for a in re.findall(r'</q>, <a href="([^"]+)">', TEXT)]
    to = [a.split(":~:text=") for a in links if ".pdf" not in a]
    assert len(links) == TEXT.count("</q>") > 50 and all(len(a) == 2 for a in to)
    assert not any(c in text for _, text in to for c in ",&- "), "these mean something else there"
    said = {w["words"] for w in WORDS}
    assert all(any(words.endswith(unquote(text)) for words in said) for _, text in to)
    assert straight_to("https://a.b/c", "6/21 Employees visit, once") == "https://a.b/c#:~:text=Employees%20visit%2C%20once"
    assert straight_to("https://a.b/c#d", "October 20. A non-public day") == "https://a.b/c#d:~:text=October%2020.%20A%20non%2Dpublic%20day"
    assert straight_to("https://a.b/c.pdf#page=8", "Any") == "https://a.b/c.pdf#page=8" and straight_to("https://a.b", "") == "https://a.b"


def test_the_page_has_them_all():
    assert "{{" not in TEXT
    assert re.findall(r'id="i(\d+)"', TEXT) and sorted(re.findall(r'id="i(\d+)"', TEXT)) == sorted(c["incident"] for c in CASES)
    waits = [int(n) for n in re.findall(r">(\d+) days?</em>", TEXT)]
    assert waits == sorted((d for c in CASES if (d := told_after(c)) is not None and d >= 0), reverse=True) == [189, 114, 63, 54, 43, 20, 11, 1]
    assert TEXT.count("the public first</em>") == 1 and ", 4 days before the company knew</small>" in TEXT
    for said in ("In nine of the 19 incidents,", "Five times it had found out within two weeks", "The other four took it from 54 to 91 days",
                 "and the other eight times it waited up to 189 days more", "For the remaining 10 incidents"):
        assert said in TEXT, said
    took = [int(n) for n in re.findall(r"<small>(\d+) days? later</small>", TEXT)]
    assert sorted(took) == sorted(d for c in CASES if (d := found_out_after(c))) and TEXT.count("<small>the same day</small>") == 2


def test_the_words_come_in_the_order_of_the_days():
    for c in CASES:
        order = [DAYS.index(w["day"]) for w in WORDS if w["incident"] == c["incident"]]
        assert order == sorted(order), c["incident"]


def test_what_suggests_an_earlier_day_has_its_words_and_does_not_count_as_one():
    hinted = [c for c in CASES if c["earlier"]]
    assert [c["incident"] for c in hinted] == ["1668"] and all(c["that_day"] and found_out_after(c) is None for c in hinted)
    assert any(w["incident"] == "1668" and w["address"] == "https://collusion.wiki/" for w in WORDS)
    assert "since 21 June</small>" in TEXT


def test_the_list_of_openai_is_told_with_its_numbers():
    assert "has them in 21 of 29." in TEXT and "in a median of 2 days, and took about three months more" in TEXT
    assert "In seven reports the day of discovery is after the list began, in September: there it has been 20 days so far." in TEXT


def test_every_mark_is_on_the_line_and_in_order():
    assert 0 < months()[0][0] < months()[-1][0] < 100
    for c in CASES:
        places = [float(p) for p in re.findall(r'<b class="\w+" style="left:([\d.]+)%', line(c))]
        assert places and all(0 < p < 100 for p in places), c["incident"]
        assert places == sorted(places), c["incident"]
        assert all(float(w) >= 0 for w in re.findall(r"width:(-?[\d.]+)%", line(c))), c["incident"]


def test_the_days_are_said_as_people_say_them():
    assert say("2026-07-09") == "9 July" and say("2026-07") == "July"
    assert at("2026-07") == at("2026-07-15")


def test_nothing_from_the_files_becomes_code():
    case = {**CASES[0], "what": "<script>alert(1)</script>"}
    words = [{**w, "words": '"<img onerror=x>'} for w in WORDS if w["incident"] == case["incident"]]
    others = [c for c in CASES if c["incident"] != case["incident"]]
    text = page([case, *others], words + [w for w in WORDS if w["incident"] != case["incident"]])
    assert "<script" not in text and "<img" not in text
