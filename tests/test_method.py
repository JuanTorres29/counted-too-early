"""The method against a textbook, against a made-up world, and against itself."""
import numpy as np

from early.curve import arrival_curve, expected, month_start
from early.data import Record, day
from early.news import with_the_news_delay

# Taylor and Ashe (1983), as printed by Mack (1993), ASTIN Bulletin 23(2): what an insurer had paid,
# by year of the accident and years gone by. The article gives 18,681 thousand still to be paid.
TRIANGLE = """
357848 1124788 1735330 2218270 2745596 3319994 3466336 3606286 3833515 3901463
352118 1236139 2170033 3353322 3799067 4120063 4647867 4914039 5339085
290507 1292306 2218525 3235179 3985995 4132918 4628910 4909315
310608 1418858 2195047 3757447 4029929 4381982 4588268
443160 1136350 2128333 2897821 3402672 3873311
396132 1333217 2180715 2985752 3691712
440832 1288463 2419861 3483130
359480 1421128 2864498
376686 1363294
344014
"""


def test_gives_the_reserve_of_the_textbook():
    rows = [[float(v) for v in line.split()] for line in TRIANGLE.split("\n") if line.strip()]
    happened, entered, paid = [], [], []
    for year, row in enumerate(rows):
        for age, total in enumerate(row):
            happened.append(year)
            entered.append(year + age)
            paid.append(total - (row[age - 1] if age else 0))
    share = arrival_curve(Record(happened, entered, paid), today=9, window=100, longest=9)
    reserve = sum(row[-1] / share[len(row) - 1] - row[-1] for row in rows)
    assert round(reserve / 1000) == 18681


def made_up(rate, wait, seed, years=(2020, 2027)):
    """Events at random, `rate` a day, each one written down after a random wait of that average."""
    draw = np.random.default_rng(seed)
    first, last = month_start(years[0], 1), month_start(years[1], 1)
    happened = np.sort(draw.integers(first, last, int(rate * (last - first))))
    return Record(happened, happened + draw.exponential(wait, len(happened)).astype(int))


def test_recovers_what_is_missing_in_a_made_up_world():
    missing, off = [], []
    for seed in range(20):
        record = made_up(3, 120, seed)
        today, later = day("2025-01-28"), day("2026-01-28")
        first, after = month_start(2024, 1), month_start(2025, 1)
        truth = record.count(first, after, later)
        missing.append(1 - record.count(first, after, today) / truth)
        off.append(expected(record, 2024, today, later) / truth - 1)
    print(f"missing {np.mean(missing):.1%}, off by {np.mean(np.abs(off)):.1%}, with its sign {np.mean(off):+.1%}")
    assert np.mean(missing) > 0.2
    assert np.mean(np.abs(off)) < 0.025
    assert abs(np.mean(off)) < 0.01


def test_the_delay_of_the_news_is_not_enough_when_the_record_is_opened_later():
    """The news comes the next day and the record 120 days after it, on average."""
    first, after, today, later = (day(d) for d in ("2024-01-01", "2025-01-01", "2025-01-28", "2026-01-28"))
    slow = made_up(3, 120, 5)
    slow.news = slow.happened + 1.0
    truth = slow.count(first, after, later)
    assert with_the_news_delay(slow, first, after, today) < 0.8 * truth
    assert abs(expected(slow, 2024, today, later) / truth - 1) < 0.05
    # when the record is opened with the news, that correction is right
    quick = made_up(3, 30, 5)
    quick.news = quick.entered
    truth = quick.count(first, after, later)
    assert quick.count(first, after, today) < 0.97 * truth
    assert abs(with_the_news_delay(quick, first, after, today) / truth - 1) < 0.02


def test_a_forecast_sees_nothing_that_came_later():
    record, today, later = made_up(1, 90, 1), day("2024-01-28"), day("2025-01-28")
    before = expected(record, 2023, today, later)
    known = record.entered <= today
    cut = Record(record.happened[known], record.entered[known], last=today)
    assert expected(cut, 2023, today, later) == before


def test_nothing_to_add_when_everything_is_written_down_the_same_day():
    record = made_up(2, 0.001, 3)
    today = day("2025-01-28")
    seen = record.count(month_start(2024, 1), month_start(2025, 1), today)
    assert abs(expected(record, 2024, today, today + 365) - seen) < 1e-6
