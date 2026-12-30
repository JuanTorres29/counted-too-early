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
discovered. A day that the list does not give is left empty.

To build them again from the originals:

```
pip install pymongo
python -m early.data aiid   FOLDER 2026-12-21 BACKUPS   # an unpacked weekly backup, its date, and a folder with older ones
python -m early.data courts FOLDER                      # copies of the list, named YYYYMMDDhhmmss.csv
python -m early.data rogue  FILE                        # incidents.csv, from https://rogueaitracker.com/data/
python -m early.data openai PAGE                        # the page of the list, as it is saved
```
