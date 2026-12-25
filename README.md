# Counted too early

Early every year, somebody counts the AI incidents of the year that just ended. The number goes into a
report and gets quoted. But the database it comes from is not done with that year: it keeps adding
incidents that happened in it, for years.

This repository measures how much is missing on the day of the reading, corrects for it, and shows
when the correction works and when it does not.

## What was printed, and what the database says now

The [AI Index](https://hai.stanford.edu/ai-index) of Stanford draws the yearly count of the
[AI Incident Database](https://incidentdatabase.ai), and the press takes it from there.

| Incidents of | Printed the next spring | In the database on 21 December 2026 |
| --- | ---: | ---: |
| 2023 | 123 | 180 |
| 2024 | 233 | 320 |
| 2025 | 362 | 482 |

The report does say, in a footnote, that the totals keep changing. The comparison is what suffers most.
A year that has just ended is put beside one that has had twelve more months to fill up, and the growth
comes out too small:

| Growth | As printed | Both years at the same age, on 28 January |
| --- | ---: | ---: |
| 2023 over 2022 | +32% | +56% |
| 2024 over 2023 | +56% | +87% |
| 2025 over 2024 | +55% in the text, +29% in the chart | +57% |

The 2026 edition gives two answers. Its text says "362 in 2025, up from 233 in 2024", and that 233 was
printed the year before, when 2024 was as young as 2025 is there. So the text happens to make the fair
comparison. The chart does not: its bar for 2024 stands at 281.

![Incidents of each year in the database, by months since the year began](figures/incidents.svg)

## The next chart will show a fall

On 21 December 2026 the database had 376 incidents for 2026 and 482 for 2025. Read at the end of
January, as for the last edition, it will show about 427 for 2026 beside 490 for 2025: the first fall
since 2021.

It should not be read as one. On 21 December 2025, the database had 334 incidents for 2025, so at the
same age 2026 has 13% more. It is not much of a rise either: until the middle of October it was behind.

| What the database will show | On 28 January 2027 | On 21 December 2027 |
| --- | ---: | ---: |
| Incidents of 2025 | 490 (487 to 494) | 551 (548 to 584) |
| Incidents of 2026 | 427 (402 to 443) | 584 (499 to 687) |

The ranges held 80% of the past answers to the same question, for periods that ended since 2024. These
forecasts were written on 25 December 2026, and `python -m early.score` will check them.

## Does it work?

Since the middle of 2023, yes. Before that it would have made things worse.

For every month since January 2022 we took the last twelve months, read them four weeks later with
only what was on record that day, and compared three guesses with what the record showed one year on.

| Average miss, for periods that ended | in 2022 | in 2023 | since 2024 |
| --- | ---: | ---: | ---: |
| The count as it was read | 40% | 17% | 22% |
| The count times last year's growth | 70% | 61% | 9% |
| The count divided by the curve | 78% | 41% | 6% |

![Twelve-month counts as read, as guessed that day, and a year later](figures/guesses.svg)

In 2022 the editors were filling in old years: half of what came in that year had happened more than
two years before. The curve took that for the normal pace and expected up to three times too many. If
they do it again, the forecasts above will be too high. It can be seen coming, because the age of what
comes in goes up: its median was 787 days in 2022, 70 in 2023, 33 in 2024, 16 in 2025 and 69 in 2026.

## Another record, the other answer

The [AI Hallucination Cases Database](https://www.damiencharlotin.com/hallucinations/) of Damien
Charlotin lists the court decisions that found invented material in a filing. On 25 December 2026 it had
195 decisions from the last quarter and 397 from the one before. It looks as if they had halved.

Here a good part of the fall is true. At the same age, the third quarter had 298 decisions and the fourth
has 195: 35% fewer. And the list has not slowed down. It took in 33 cases a week from July to September,
and 30 a week since.

![Court decisions of each quarter on the list, by days since the quarter began](figures/decisions.svg)

So one fall is an effect of the calendar and most of the other is not, and the raw counts of the two look
alike.

We make no forecast for this list. Its pace has changed too much: in 14 past readings, the curve missed by
11% and the plain count by 10%.

## How it works

It is the method that was used to read AIDS diagnoses before all the reports were in
([Lagakos and others, 1988](https://doi.org/10.1093/biomet/75.3.515)), and the one insurers use for
accidents that nobody has claimed for yet. Take every incident that was on record when it was 90 days
old, and ask what part of them arrived that very day. Do the same for every other age, chain the parts
together, and you know how complete a count is at each age. Divide by that. It learns from the arrivals
of the last twelve months only, because the pace of the editors changes.

The method is in [`early/curve.py`](early/curve.py), and it is checked against things we did not make:

- **The three printed charts.** The dates of entry are rebuilt from the database's own records. If they
  are right, there must be a day on which the database showed exactly what the report printed. There is
  one for each edition. Of the 39 bars, 30 come out exact. The other nine are off by one, in the same
  three years each time.
- **A classic article.** Given the insurance figures in
  [Mack (1993)](https://www.casact.org/library/astin/vol23no2/213.pdf), it returns the total printed there,
  18,681 thousand.
- **A made-up world** where the truth is known: it finds what is missing with an average error under 1%.

## What it does not say

- **How many AI incidents happened.** Many are never reported anywhere. This is only about what the
  database will show later.
- **How dangerous AI is.** More use, more press or more editors also give more incidents.
- **The exact day of entry for all of them.** For the 172 incidents that were there before the database
  moved in April 2022, it is the day on which the first report was sent in.

## If you use these counts

- Compare years at the same age: this January's count with the one you made last January, not with last
  year's count as it stands now.
- To estimate where the new year will end up, multiply it by how much the count of the year before has
  grown since you read it. That one line does most of the work.
- Print the day on which you read the database.
- If you run a database, publish the day on which each record was created. The AI Incident Database has
  [an open proposal](https://github.com/responsible-ai-collaborative/aiid/issues/4049) for that, and
  [`data/aiid.csv`](data/aiid.csv) has it rebuilt for 1,898 incidents.

## Run it

```
pip install -r requirements.txt
python -m early.printed     # the three charts against the rebuilt dates
python -m early.backtest    # would it have worked?
python -m early.now         # today's counts and the forecasts
python -m early.courts      # the court decisions
python -m early.figures
python -m pytest tests
```

The two records come reduced to dates: no names, no titles, no text.
[Where they come from, and their licences](data/README.md). The code is under the [MIT licence](LICENSE).
