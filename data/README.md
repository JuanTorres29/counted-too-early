# The data

| File | What it holds | Source | Licence |
| --- | --- | --- | --- |
| `aiid.csv` | One line per incident: its number, the day it happened and the day it got into the database | [AI Incident Database](https://incidentdatabase.ai), weekly backup of 21 December 2026 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| `courts.csv` | How many decisions of each day were on the list, in 30 dated copies from June 2025 to December 2026 | AI Hallucination Cases Database, Damien Charlotin, https://www.damiencharlotin.com/hallucinations/. The older copies are from the Internet Archive | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `ai_index.csv` | The height of every bar in the chart of AI incidents | AI Index Report, chapter 3, figure 3.1.2 of the [2024 edition](https://hai.stanford.edu/assets/files/hai_ai-index-report-2024_chapter3.pdf) and figure 3.2.1 of the [2025](https://hai.stanford.edu/assets/files/hai_ai-index-report-2025_chapter3_final.pdf) and [2026](https://hai.stanford.edu/assets/files/ai_index_report_2026_chapter_3_responsible_ai.pdf) editions | Facts, measured on the page |

**The day an incident got in.** The identifier of each record holds the second in which it was created
(`entered_from` says `record`). On 13 April 2022 the database moved and the 172 records it had were
stamped again, so for those the date is that of the first report anyone sent in (`first report`).

**The height of the bars.** The report only prints the number of the last bar. The others are drawn to
scale in the PDF, and dividing by the last one gives whole numbers for all of them.

**The copies of the court list.** A case that is new in a copy came in on some day since the copy before.
It is shared out evenly among those days.

To build them again from the originals:

```
python -m early.data aiid   FOLDER 2026-12-21
python -m early.data courts FOLDER
```
