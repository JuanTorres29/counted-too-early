# The data

| File | What it holds | Source | License |
| --- | --- | --- | --- |
| `aiid.csv` | One line per incident: its number, the day it happened, the day of the first news about it, the day it got into the database, who caused it and its kind | [AI Incident Database](https://incidentdatabase.ai), weekly backup of 21 December 2026 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| `kinds.csv` | The name of each kind of risk | The domains of the [MIT AI Risk Repository](https://airisk.mit.edu) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `aiid_backups.csv` | How many incidents of each year since 2012 the database showed in 66 older weekly backups: every one from March 2021 to July 2022, and four until January 2026 | Its [weekly backups](https://incidentdatabase.ai/research/snapshots/) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| `aiid_first_seen.csv` | For each incident in them, the last backup without it and the first one with it | The same | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| `courts.csv` | How many decisions of each day were on the list, in 30 dated copies from June 2025 to December 2026 | AI Hallucination Cases Database, Damien Charlotin, https://www.damiencharlotin.com/hallucinations/. The older copies are from the Internet Archive | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `rogue.csv` | One line per incident of an AI agent: the day it happened, the day it was first reported, who started it and its page | [Rogue AI Tracker](https://rogueaitracker.com), `incidents.csv` of 25 December 2026 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `openai.csv` | One line per report of a developer about its own models: the day it happened, the day it was discovered, the day it was posted, and its page | [OpenAI's list of reports](https://openai.com/safety-alignment/misalignment-reports/), as it was on 30 December 2026 | Facts, given on the page |
| `cases.csv` | One line per incident of 2026 in which an AI went after its own goals: the day it happened, the day somebody noticed, the day on which the developer of the model knew, the day it was public, who noticed and told it first, whose AI it was and what it did in one line | The reports that the AI Incident Database keeps about each one, read on 30 December 2026, `openai.csv` for the six that come from there, and three sources outside the database | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| `cases_words.csv` | The words behind those days: for each incident and each day, the report that gives it, its address and a quote of up to 30 words. A quote is missing where the day is the one of the report itself | The same reports. `report` is empty where the source is not in the database | The quotes belong to those who wrote them |
| `manifold.csv` | For 17 of those incidents, the day on which whoever was running the agent found out, and a note where that day cannot be compared with ours | [Agent Incident Ledger](https://www.manifold.security/incidents) by Manifold, as it was on 30 December 2026. The page of each one is `https://www.manifold.security/incidents/` and the second column | Free to use with credit and a link, says [its method](https://www.manifold.security/incidents/methodology) |
| `tracker.csv` | Which incident of Rogue AI Tracker is each of the 19, and the day it was first reported there. Both are empty if it does not have it. 1642 is not in `rogue.csv`, because it has no date for the event | The same `incidents.csv` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `ai_index.csv` | The height of every bar in the chart of AI incidents | AI Index Report, chapter 3, figure 3.1.2 of the [2024 edition](https://hai.stanford.edu/assets/files/hai_ai-index-report-2024_chapter3.pdf) and figure 3.2.1 of the [2025](https://hai.stanford.edu/assets/files/hai_ai-index-report-2025_chapter3_final.pdf) and [2026](https://hai.stanford.edu/assets/files/ai_index_report_2026_chapter_3_responsible_ai.pdf) editions | Facts, measured on the page |

**The day an incident got in.** The identifier of each record holds the second in which it was created
(`entered_from` says `record`). On 13 April 2022 the database moved and the records it had were stamped
again. But the backup of 11 April 2022 still has the identifiers from before, one for each report, and the
oldest one of an incident is the day it was opened (`record before the move`). The first 73 were loaded
together on 21 July 2019.

**The day of the first news.** The oldest date among the reports that the database keeps about an incident.

**Who caused it, and its kind.** They come in the same backup, from MIT's
[AI Incident Tracker](https://airisk.mit.edu/ai-incident-tracker). A program of Arcola AI sorts the incidents,
and `classified_by` says which version of it. A person has corrected one of the 1,899.

**The height of the bars.** The report only prints the number of the last bar. The others are drawn to
scale in the PDF, and dividing by the last one gives whole numbers for all of them.

**The copies of the court list.** They are not evenly spaced. The count at an age that falls between two
copies is read on a straight line between them, so it is approximate.

**The weekly page.** `live/history.csv`, with one line for each week, and the files of the page are made from
the weekly backups of the AI Incident Database and carry its license.

**The incidents of agents.** Rogue AI Tracker had 260, and here are the 175 with a date for the event itself.
When only the month is known, the last day of it counts. The page is
`https://rogueaitracker.com/incidents/` and the last column.

**The reports of a developer.** The list had 29 reports and three notices, and here are the reports. The page of
each one is `https://openai.com/safety-alignment/misalignment-reports/` and the last column. If a report covers
several incidents, the first one counts. `or before` means that the report only says the day by which it had been
discovered. The list leaves out the day of discovery of five reports, and it was taken from the page of each one.
A day that neither of them gives is left empty.

## The incidents read one by one

`cases.csv` has the 19 incidents of 2026 of kind 7.1, an AI pursuing its own goals in conflict with human goals
or values. These are the rules with which they were read:

| Column | What it holds |
| --- | --- |
| `happened` | The first day on which the AI did what it should not have done |
| `noticed` | The first day on which any person noticed that something was wrong, even without knowing that an AI was behind it |
| `noticed_by` | Who that was: the developer of the model, those who were running the agent (`operator`), those who suffered it (`affected`) or somebody else (`outsider`) |
| `developer_knew` | The first day on which the developer knew that its AI was behind it |
| `that_day` | `or before`, if the reports only show that the developer knew by that day: for example, because it answered about it |
| `earlier` | In that case, what suggests that it knew sooner, in our words |
| `public` | The first day on which the public knew that an AI had done it |
| `told_by` | Who told the public first, with the same words |
| `developer`, `what` | Whose AI it was, and what it did, in our words. `not confirmed` means that the company had not said so in the reports |

A day has the form `2026-07` if only the month is known, and it is empty if no report gives it. It is never worked
out from the date of a news story, unless that story was the first time that the public knew. If an incident covers
several events, the first one counts.

The words that give each day are in `cases_words.csv`. The rules were written before the first case was read, and one
of them changed later, as this paragraph says. The seven answers in which the two readings differed are in
1633 (when it happened), 1710 (who noticed, and what the developer knew), 1779 (when it happened) and 1797 (when it
was public, and who told it). The last one showed that a rule was not clear. In 1797 the attack was public from May,
and only in September did the public know that an AI had done it, so `public` now asks for that day. One more answer
was changed: in 1800 both readings gave the day of the story as the day somebody noticed, which the rules do not
allow, so it is empty.

The six from OpenAI have the days of `openai.csv`, with one exception. The company had told part of 1802 before it
opened the list, in [a post of 20 July 2026](https://openai.com/index/safety-alignment-long-horizon-models/) that
Rogue AI Tracker found, so that is the day on which it was public.

### What was corrected

At first we only read the reports that the database keeps, and the page said that the day was missing wherever they
do not give it. On 30 December 2026, the day it came out, we looked for those days outside, with a search for each
incident, and compared all of them with Manifold's ledger. Later that day we checked the rows again, against their
sources, and compared the day on which each one happened with Rogue AI Tracker. Eight rows changed:

| Incident | It said | It says |
| --- | --- | --- |
| 1604 | The company knew by 21 July | It knew on 20 July, four days after the public. The day is in [a later account by OpenAI](https://openai.com/index/hugging-face-incident-and-the-road-ahead/) |
| 1633 | The companies knew by 4 August | They knew on 3 August, when the institute told them, says its [technical report](https://cdn.prod.website-files.com/663bd486c5e4c81588db7a1d/6a724858f7db25c81487016d_Security%20Incident%20INC-2026-07-28-01.pdf) |
| 1642 | It was public on 30 April | It was public on 10 April, in [a post that was deleted later](https://vibegraveyard.ai/story/openclaw-gym-reservation-cancellation/) |
| 1649 | It did not say when it happened | In July. [Meta](https://research.meta.ai/blog/addressing-third-party-testing-misconfiguration-muse-spark-1-1) says that the test began early that month, and [Irregular](https://www.irregular.com/research/addressing-recent-incidents-ongoing-findings-and-path-forward), which ran it, that another customer told of the same problem on the 30th |
| 1668 | It happened on 11 May | It happened on 24 May, when the agents first wrote in that wiki. On 11 May they had tried [another one](https://collusion.wiki/) |
| 1668 | The company knew by 4 September | The same, and now with three signs that it had known for longer. Reuters says "weeks", which both readings had quoted and the table left out. OpenAI [writes](https://openai.com/hugging-face-incident-and-misalignment/) of the day when it "initially discovered this wiki activity", and does not say which. And the researchers saw visits to the wiki from its addresses since 21 June |
| 1710 | It did not say when it happened | On 17 June, says [the report](https://transluce.org/us-canada-gov) of the researchers who found it |
| 1779 | It happened in May | On 10 May, the day of the first edit on [the list that Wikimedia published](https://security.wikimedia.org/data/openai-wikimedia-edits-2026-10-04.csv) |
| 1797 | Researchers traced the packages to agents of OpenAI | The same, and what OpenAI answers: its agents used the site for harmless tasks, and it could not verify the rest |

The page also promised the words behind every day, and it did not have any for the day on which each incident
happened. They were added the same day. Two incidents have no such day (1642 and 1774), because nobody gives it. For
some hours these notes said that they were four. Rogue AI Tracker had the month of 1649 and the day of 1710, and our
own copy of it too.

The ledger has 17 of the 19 as incidents of their own, and its day is the one on which whoever was running the agent
found out. In eight of them that was the company that made the model, and both records give its day. It is the same
in seven. In 1604 they are a day apart: the ledger counts from the alert of 19 July, and we count from the day on which
OpenAI connected it with the attack. For 1668 the ledger works out 21 June from the visits that the wiki recorded, and
we keep the day on which somebody says that the company knew. The ledger does not have the day of 1751, which the police
of Philadelphia gave.

Rogue AI Tracker has 16 of the 19. The day on which the public knew is the same in 13, and in 1642, 1649 and 1710 ours
is earlier. For 15 it says when they happened. It is the same day in 12 and the same month in 1649. In 1633 and 1797
ours is three and six days earlier, because we count from the first thing that the agents did.

## Building them again

From the originals:

```
pip install pymongo
python -m early.data aiid   FOLDER 2026-12-21 BACKUPS   # an unpacked weekly backup, its date, and a folder with older ones
python -m early.data courts FOLDER                      # copies of the list, named YYYYMMDDhhmmss.csv
python -m early.data rogue  FILE                        # incidents.csv, from https://rogueaitracker.com/data/
python -m early.data openai PAGE FOLDER                 # the page of the list, and a folder with the page of each report
```
