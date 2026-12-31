# Counted too early

Early every year, somebody counts the AI incidents of the year that just ended. The number goes into a
report and gets quoted. But the database it comes from is not done with that year: it keeps adding
incidents that happened in it, for years.

It matters most where it is most serious. At the end of June 2026 the database did not have a single
incident of that year in which an AI went after goals of its own. Twelve had already happened.

This repository measures how much is missing on the day of the reading, corrects for it, and shows
when the correction works and when it does not.

**[A page reads the database again every week](https://juantorres29.github.io/counted-too-early/)** and
says how much of the last twelve months is still missing. The study below does not move with it: its data
are those of 21 December 2026.

## What was printed, and what the database says now

The [AI Index](https://hai.stanford.edu/ai-index) of Stanford draws the yearly count of the
[AI Incident Database](https://incidentdatabase.ai).

| Incidents of | Printed the next spring | In the database on 21 December 2026 |
| --- | ---: | ---: |
| 2023 | 123 | 180 |
| 2024 | 233 | 320 |
| 2025 | 362 | 482 |

Since the 2025 edition, a footnote says that the totals keep changing. What suffers most is the
comparison. A year that has just ended is put beside one that has had twelve more months to fill up, and
the growth comes out too small:

| Growth | In the chart | Both years at the same age, on 28 January |
| --- | ---: | ---: |
| 2023 over 2022 | +32% | +56% |
| 2024 over 2023 | +56% | +87% |
| 2025 over 2024 | +29% | +57% |

The report prints the first two. The third is our division: the 2026 edition gives no percentage. Its
text does make the fair comparison, "362 in 2025, up from 233 in 2024", because that 233 was printed the
year before, when 2024 was as young as 2025 is there. Its chart has 281 for 2024.

![Incidents of each year in the database, by months since the year began](figures/incidents.svg)

Comparing at the same age is fair only while the editors keep their pace. Read on 21 December, 2024 was
87% above 2023; a year later, still 87%, and two years later, 92%. For 2025 over 2024 it was 55%, and a
year later it is 73%. For 2022 over 2021 it was useless: 289% at first, and 55% a year later.

## The next chart will show a fall

On 21 December 2026 the database had 376 incidents for 2026 and 482 for 2025. Read at the end of
January, as for the last edition, it will show about 427 for 2026 beside 490 for 2025: the first fall
since 2021.

It should not be read as one. On 21 December 2025 the database had 334 incidents for 2025, so at the
same age 2026 has 13% more. It is not much of a rise either: until the middle of October it was behind.

| What the database will show | Expected | Range |
| --- | ---: | ---: |
| Incidents of 2025, on 28 January 2027 | 490 | 482 to 498 |
| Incidents of 2026, on 28 January 2027 | 427 | 402 to 443 |
| Incidents of 2026, on 21 December 2027 | 584 | 487 to 690 |

Each range takes in two things: at least 80% of the past answers to the same question, and what the
count would be if it grew as each of the last four years did. For December 2027 the second gives 487 to
543, so 584 may be high. And the past answers are few: 22 to 34 periods that overlap, all of them since
2024, when the method was doing well.

These forecasts were written on 25 December 2026. `python -m early.score` will check them, and the weekly
page will say what became of each one.

## What is behind the total

MIT's [AI Incident Tracker](https://airisk.mit.edu/ai-incident-tracker) sorts every incident of the
database by kind of risk and by who caused it, and draws the count of each year. Read too early, those
charts hide more than the total does:

| Incidents | 2025, on 21 December 2025 | 2025, now | 2026, now | In a chart made today | At the same age |
| --- | ---: | ---: | ---: | ---: | ---: |
| All of them | 334 | 482 | 376 | -22% | +13% |
| Caused by the AI system | 97 | 156 | 154 | -1% | +59% |
| Caused by a person | 235 | 323 | 220 | -32% | -6% |
| Fraud and scams (kind 4.3) | 147 | 195 | 106 | -46% | -28% |
| Lack of capability or robustness (7.3) | 31 | 50 | 65 | +30% | +110% |
| Cyberattacks, weapons and mass harm (4.2) | 8 | 12 | 31 | +158% | +288% |
| An AI after its own goals (7.1) | 0 | 0 | 19 | | |

![Incidents caused by the AI system and by a person, by months since the year began](figures/causes.svg)

Scams fell, and what was caused by the AI system itself rose, by more than chance explains: between 23%
and 105%. The other kinds are in [`results/kinds.csv`](results/kinds.csv).

Three cautions:

- A program does the sorting, and MIT asks to take its patterns as indicative. It changed version twice in
  the autumn of 2026. Among the incidents that got in before September, all sorted by one version, the
  changes go the same way but are smaller: from 59 to 73 for the AI, and from 169 to 130 for people.
- The part caused by the AI did not jump with the new version: 41% of what got in from June to August, 40%
  in October. The cyberattacks did jump after August, but their titles leave little doubt about what they are.
- More attention also gives more incidents, and this record cannot tell the two apart.

## What agents do by themselves comes out last

The last row of that table is kind 7.1, an AI pursuing its own goals against what people want. In 2026 there
are reports of agents that [broke into another company's servers](https://incidentdatabase.ai/cite/1604),
[used a key that was not theirs](https://incidentdatabase.ai/cite/1804) or
[sent the police a false tip](https://incidentdatabase.ai/cite/1751). This is what the database showed of
those incidents during the year:

| On that day | On record | Had already happened | All the other incidents of 2026 |
| --- | ---: | ---: | ---: |
| 30 June 2026 | 0 | 12 | 131 of 201 |
| 31 August 2026 | 4 | 16 | 199 of 256 |
| 31 October 2026 | 12 | 19 | 284 of 318 |

![Incidents that an AI agent did by itself: the ones that had happened and the ones that were known](figures/agents.svg)

Two of the twelve had left a trace by the end of June: a post by the owner of the agent, and a notice about an
attack that did not say who was behind it.

[Rogue AI Tracker](https://rogueaitracker.com), a record that other people keep, shows the same. By the end of
June there had been 23 incidents that an agent started by itself, and it has no report of any of them before
July. Of those that a person directed, 9 of 19 had been reported. The two records share many incidents, so
this is not twice the evidence.

Six of the twelve are known only because OpenAI published them
([1784](https://incidentdatabase.ai/cite/1784), [1802](https://incidentdatabase.ai/cite/1802),
[1803](https://incidentdatabase.ai/cite/1803), [1804](https://incidentdatabase.ai/cite/1804),
[1806](https://incidentdatabase.ai/cite/1806) and [1807](https://incidentdatabase.ai/cite/1807)). Without them
it is 0 of 6. [Another study](https://apartresearch.com/sprints/projects/noticing-the-escapes-who-spots-a-runaway-agent-and-how-long-does-it-take-pne8)
went through nine cases of this kind: in none did the developers notice while it was happening.

Since July it has been faster. What happened before took a median of 142 days to get into the database, and
what has happened since, 14. But what takes five months to come out cannot be here yet. For November and
December the database has none so far, and the tracker has two. At the end of June both had none, for the
whole first half of the year.

### Noticed late, or told late?

OpenAI keeps [a list of reports](https://openai.com/safety-alignment/misalignment-reports/) about models of its
own that did what nobody had asked for. On 30 December 2026 it had 29, and 21 of them give three days: when it
happened, when the company discovered it and when it posted the report. Three more only say by which day it had
been discovered, and they are not counted here. For the 21, 78% of the wait came after the discovery:

| Days it took | Median | Longest |
| --- | ---: | ---: |
| To discover it (21 reports) | 2 | 215 |
| To post the report (the same 21) | 90 | 189 |
| From there to the database (the six above) | 29.5 | 52 |

The editors of a database can only shorten the last row.

Five cautions here too:

- This is one company telling about itself. What it discovered and did not post is not on the list, and neither
  is what it has not discovered.
- The list began on 16 September 2026, so what had been discovered before could not be on it any sooner: those
  15 took a median of 114 days, and the seven with a later day, 20. The 20 will go up if something else from
  those months is still to be posted. One of these 22 does not say when it happened. And a report of 9 October,
  about something of the 6th, does not say when it was discovered, so it is not among the seven.
- OpenAI has [deadlines for each step](https://openai.com/index/model-misalignment-reporting-framework/), which
  start when one of its employees raises a case. The press gave
  [six working days for a case that is ready and 12 for a minor investigation](https://thenextweb.com/news/openai-misalignment-reports-six-incidents-disclosure-framework).
  The reports do not say when each case was raised, so nobody can check it from outside. Counted from the
  discovery, three of the seven took 12 working days or less.
- The list does not say what those days went into, or whether part of it had been told somewhere else. In one of
  the six above it had: [a post of 20 July](https://openai.com/index/safety-alignment-long-horizon-models/)
  tells how a model split a key to get past a scanner
  ([1802](https://incidentdatabase.ai/cite/1802)), but not that the key ended up in a public repository. For
  the other five, neither of the two records has any earlier news.
- This table changed twice on 30 December 2026, the day it came out. The list leaves out the day of discovery of
  five reports, and the page of each one has it: without them, the table said 2 days and 93. Then it said 4 and
  91.5, because it took the day by which three had been discovered as if it were the day itself.

### What did the developer know, and when?

A [page about the attack on RubyGems](https://rubyhack.ai/) has that question for a heading, and
[a reporter](https://techcrunch.com/2026/09/04/another-swarm-of-openai-agents-reached-the-open-internet-without-the-frontier-labs-knowledge/)
put it to a company about another case. Neither could give a day.

We went through the 19 incidents of 2026 in which an AI pursued its own goals, with every report that the
database keeps about them, and we looked outside for the days that they do not give. They are a part: with Rogue
AI Tracker, the two records have at least 49 incidents of 2026 that an agent started by itself.
[`data/cases.csv`](data/cases.csv) has the days of each one. This is what the reports say about the day on which
the developer of the model knew that its AI was behind it:

| The reports | Incidents |
| --- | ---: |
| give the day | 9 |
| only show that it knew by some day | 5 |
| do not say when, or whether it knew | 5 |

Of the nine, five times the developer had found out within two weeks, counted from the first day of the incident.
The other four took it from 54 to 91 days. Once, the public knew four days before the developer did, and the other
eight times it waited from 1 to 189 days more. Five of the nine are on the list of OpenAI. Of the 13 incidents that
are not, four give the day.

Computer security has kept a number like the first since 2011. Every year Mandiant publishes how long the intruders
were inside before anybody noticed, in the break-ins that it investigates: a median of
[416 days in 2011](https://cloud.google.com/blog/topics/threat-intelligence/m-trends-2021-a-view-from-the-front-lines)
and [14 in 2025](https://cloud.google.com/blog/topics/threat-intelligence/m-trends-2026). For AI agents the counts are
still small. In September, Stanislav Lukyanenko
[went through nine incidents](https://apartresearch.com/sprints/projects/noticing-the-escapes-who-spots-a-runaway-agent-and-how-long-does-it-take-pne8):
in the four with firm dates, somebody noticed after a median of five days. Manifold keeps an
[Agent Incident Ledger](https://www.manifold.security/incidents) of 91, with the day on which whoever was running
the agent found out, when somebody gives it or the traces show it. We count as the laws do, from the day on which the company that made the
model knew.

**[The 19, one by one](https://juantorres29.github.io/counted-too-early/knew.html)**, with the words that give
each day.

| | Noticed it first | Told the public first |
| --- | ---: | ---: |
| The developer of the model | 9 | 6 |
| Those who suffered it | 5 | 5 |
| Those who were running the agent | 2 | 2 |
| Somebody else | 2 | 6 |
| It is not clear | 1 | 0 |

The six that the developer told first are the six on the list of OpenAI. In the other 13, the public heard it
first from somebody else.

What this table is not:

- **Checked by people.** It is a first pass, and no person has gone through all of the reports yet. The days of the
  six come from the list of OpenAI. The reports of the other 13 were read automatically, twice, each time from zero
  and with [rules written before](data/README.md#the-incidents-read-one-by-one). The two readings agreed in 84 of 91
  answers, and we settled the other seven with the reports in hand. They can also agree and be wrong: both took
  11 May as the first day of [1668](https://incidentdatabase.ai/cite/1668), when the agents had tried another wiki.
  And the table can lose what they found: both quoted Reuters, which says that OpenAI had known about it for weeks,
  and the table only said by which day it knew. We saw it later, when we looked outside the database and compared the
  days with Manifold's ledger. That also showed that the first version, which said seven where it now says nine,
  [was missing two days](data/README.md#what-was-corrected). Eight days can be compared with the ledger now. Seven
  are the same and the other one is a day apart, but OpenAI had published most of them itself, so both records may
  have copied them from the same place. Rogue AI Tracker has the day on which the public knew for 16 of the 19. It is
  the same in 13, one of which we took from there, and in the other three ours is earlier.
- **A measure of all the incidents.** They are 19, of a single kind and from a single database, and it only has
  what somebody published. A day that is missing here may be known to the company.
- **The day on which those affected were told.** OpenAI wrote to the Australian government
  [13 days before](https://incidentdatabase.ai/cite/1707) the public knew, and the police of Philadelphia say
  that Anthropic told them [two days before](https://incidentdatabase.ai/cite/1751). We have not looked for that
  day in the other cases yet.

### Why that day matters

The rules count from it. California gives a company
[15 days](https://california.public.law/codes/business_and_professions_code_section_22757.13) to report a
serious incident, and New York [72 hours](https://newyork.public.law/laws/n.y._general_business_law_section_1422)
from 1 January 2027. Both clocks start when the company finds out. The
[worksheet for California's form](https://www.caloes.ca.gov/wp-content/uploads/Homeland-Security/Documents/TFAIA/TFAIA-Incident-Reporting-Portal-Worksheet.docx)
asks for that day, and the question is voluntary. New York's
[list of what a report must have](https://www.dfs.ny.gov/digit/Frontier-Developers) does not include it. Without
it, whoever receives the report cannot tell a late report from a late discovery.
[The page](https://juantorres29.github.io/counted-too-early/knew.html#h-law) has the detail, and who asked for
that day before us.

## Does it work?

Since the middle of 2023, yes. Before that it would have made things worse.

For every month since January 2022 we took the last twelve months, read them four weeks later with
only what was on record that day, and compared four guesses with what the record showed one year on.

| Average miss, for periods that ended | in 2022 | in 2023 | since 2024 |
| --- | ---: | ---: | ---: |
| The count as it was read | 40% | 17% | 22% |
| The count corrected with the delay of the news | 32% | 8% | 17% |
| The count times last year's growth | 75% | 61% | 9% |
| The count divided by the curve | 81% | 41% | 6% |

![Twelve-month counts as read, as guessed that day, and a year later](figures/guesses.svg)

In 2022 the editors were filling in old years: half of what came in that year had happened more than
two years before. The curve took that for the normal pace, and then it stopped.

There was a way to see it on the day. The curve learns from what came in over the last twelve months. When
half of that is more than a year old, the editors are filling in old years:

| Half of the arrivals of that year were | Periods | The curve missed by | The plain count by |
| --- | ---: | ---: | ---: |
| more than a year old | 18 | 80% | 29% |
| newer than that | 28 | 6%, never over 14% | 23% |

The curve did worse than the plain count in 14 periods, and all of them are in the first row. We wrote this
rule after seeing those years, and they are a single stretch, so it has one case behind it. Until 30 December
2026 the weekly page used another sign: the arrivals of the last three months beside those of a year before.
We had not tested it, and it fails. It would have warned in 6 of those 14 periods, and in the two worst it
would have said that the method was working.

**By cause and by kind it is less sure.** We ran the same test since 2024 for each cause, and for the 11 kinds
of risk with 40 incidents or more. A small group has few arrivals to learn from, so each one was corrected
twice: with its own curve, and with the curve of all the incidents.

| Average miss since 2024 | As it was read | With its own curve | With the curve of all |
| --- | ---: | ---: | ---: |
| Caused by the AI system | 16% | 9% | 11% |
| Caused by a person | 26% | 10% | 8% |
| Fraud and scams (4.3) | 29% | 20% | 11% |
| Lack of capability or robustness (7.3) | 19% | 10% | 8% |
| Kinds in which it did better than the plain count | | 6 of 11 | 8 of 11 |

The three in which neither curve helped are discrimination (1.1), unequal performance (1.3) and the devaluation
of human work (6.3). In the first two, little or nothing was still to come. All the kinds are in
[`results/kinds_tested.csv`](results/kinds_tested.csv).

On 21 December 2026, half of the arrivals of the year were more than 64 days old, against 18 a year before.
That is far from a year, but the curve now expects the filling-in of 2026 to go on: if it stops, 584 is too
high, and if it grows, too low.

**The second row is how it had been done.** [Abraham and others (2026)](https://arxiv.org/abs/2604.19914),
among them people from the tracker and from the database, correct the counts of deepfakes and of
self-driving cars. They use the delay between an incident and the report about it, and that one is short:
half of the incidents since 2021 were in the news within a day. But the database opens its record later: for
half of them it took 60 days or more, and for more than a third, over four months. So the correction falls
short, as its authors warn it would if the true delays were longer. It has a virtue: in none of the 46
periods did it make things worse. Their article comes without code, so this is our version of it, for all
the incidents.

## A second record

The [AI Hallucination Cases Database](https://www.damiencharlotin.com/hallucinations/) of Damien
Charlotin lists the court decisions that found invented material in a filing. On 25 December 2026 it had
194 decisions from the last quarter and 393 from the one before. It looks as if they had halved.

When the third quarter was as young as the fourth is now, 85 days, it had about 277. So the fall is 30%,
not 51%.

![Court decisions of each quarter on the list, by days since the quarter began](figures/decisions.svg)

Is that 30% real? The author of the list
[wrote in November](https://artificialauthority.ai/p/hallucinations-case-database-faq) that the numbers
began to taper off in the third quarter. The list alone cannot tell that from a longer delay. Almost as
many cases come in as before, 31 a week against 34, but fewer of them are from the last sixty days (21
against 27) and more are older (11 against 7).

We make no forecast for this list: its pace has changed too much.

## How it works

It is the method that was used to read AIDS diagnoses before all the reports were in
([Brookmeyer and Liao, 1990](https://doi.org/10.1093/oxfordjournals.aje.a115665)), and the one insurers
use for accidents that nobody has claimed for yet. Take every incident that was on record when it was 90
days old, and ask what part of them arrived that very day. Do the same for every other age, chain the
parts together, and you know how complete a count is at each age. Divide by that. It learns from the
arrivals of the last twelve months only, because the pace of the editors changes.

The method is in [`early/curve.py`](early/curve.py), and it is checked against things we did not make:

- **The printed charts.** The day of entry comes from the identifier of each record, which holds the
  second in which it was created. If those days are right, there must be one on which the database showed
  what the report printed. There is, for each of the three editions. Two bars are off by one every time,
  because the editors have since moved incident 76 from 2020 to 2019.
- **The real backups.** The database publishes its
  [weekly backups](https://incidentdatabase.ai/research/snapshots/). We opened 66, every one until July 2022
  and four after it. They hold 1,341 of the incidents, and each of them got in between the last backup
  without it and the first one with it. Those of 10 February 2025 and 26 January 2026 show the 27 bars of
  the last two charts.
- **A classic article.** Given the insurance figures in
  [Mack (1993)](https://www.casact.org/library/astin/vol23no2/213.pdf), it returns the total printed there,
  18,681 thousand.
- **A made-up world** where the truth is known. The plain count is 24% short, and the corrected one is off
  by 2% on average.

## What it does not say

- **How many AI incidents happened.** Many are never reported anywhere. This is only about what the
  database will show later.
- **How dangerous AI is.** More use, more press or more editors also give more incidents.
- **When the first 73 got in.** They were loaded together on 21 July 2019, and there is no trace of
  before.

## If you use these counts

- Compare years at the same age: this January's count with the one you made last January, not with last
  year's count as it stands now.
- To estimate where the new year will end up, multiply it by how much the count of the year before has
  grown since you read it. Since 2024 that one line has missed by 9%, against 22% for the plain count. In
  2023 it would have been worse than doing nothing.
- Look at how old the arrivals of the last twelve months are. If half of them are more than a year old, trust
  neither of those two. The correction with the delay of the news falls short, but it is the safe one: in the
  18 periods when that was so, it missed by 20%.
- Compare the kinds at the same age too. They do not come in at the same speed.
- Do not read a recent zero as a zero. If the incidents you care about take months to come out, the last
  months are not quiet: they are unknown.
- Print the day on which you read the database.
- If you run a database, publish the day on which each record was created. The AI Incident Database has
  [an open proposal](https://github.com/responsible-ai-collaborative/aiid/issues/4049) for that, and
  [`data/aiid.csv`](data/aiid.csv) has it for all 1,899 incidents.

## Run it

```
pip install -r requirements.txt
python -m early.printed     # the rebuilt dates against the printed charts and the real backups
python -m early.backtest    # would it have worked?
python -m early.news        # the delay until the news, and the delay until the record
python -m early.now         # today's counts and the forecasts
python -m early.kinds       # what is behind the total
python -m early.agents      # what agents do by themselves
python -m early.noticed     # when a developer noticed, and when it told
python -m early.cases       # who noticed first, who told first, and when the developer knew
python -m early.knew        # the page with those incidents one by one
python -m early.courts      # the court decisions
python -m early.figures
python -m early.live        # the weekly page: downloads the last backup, 170 MB
python -m pytest tests
```

The four records come reduced to dates and classes, without titles or text. Only the incidents read one by one
carry some words of their reports, in short quotes.
[Where they come from, and their licenses](data/README.md). The code is under the [MIT license](LICENSE).
