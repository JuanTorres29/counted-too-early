"""The five figures of the README.

    python -m early.figures
"""
from . import agents
from .backtest import RESULTS
from .courts import at_age, climb, name
from .curve import expected, month_start
from .data import DATA, aiid, court_copies, day, read

FIGURES = DATA.parent / "figures"
INK, SOFT, RULE, PALE = "#14181d", "#4b5560", "#dfe4ea", "#b4bfca"
BLUE, ORANGE = "#1b5fa8", "#d9822b"
MONTH = 365.25 / 12


class Chart:
    def __init__(self, width, height, left, right, top, bottom, x, y, label):
        self.box, self.x, self.y = (left, right, top, bottom), x, y
        self.size, self.label, self.parts = (width, height), label, []

    def px(self, v):
        left, right = self.box[:2]
        return left + (v - self.x[0]) / (self.x[1] - self.x[0]) * (self.size[0] - left - right)

    def py(self, v):
        top, bottom = self.box[2:]
        return self.size[1] - bottom - (v - self.y[0]) / (self.y[1] - self.y[0]) * (self.size[1] - top - bottom)

    def text(self, x, y, words, color=INK, size=11, anchor="start", bold=False):
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" '
                          f'text-anchor="{anchor}" font-weight="{600 if bold else 400}" '
                          f'paint-order="stroke" stroke="#fff" stroke-width="4">{words}</text>')

    def line(self, points, color, width=2, dash=""):
        path = " ".join(f"{self.px(x):.1f},{self.py(y):.1f}" for x, y in points)
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="{width}" '
                          f'stroke-linejoin="round" stroke-linecap="round"{extra}/>')

    def dot(self, x, y, color, r=4.5):
        self.parts.append(f'<circle cx="{self.px(x):.1f}" cy="{self.py(y):.1f}" r="{r}" fill="{color}" '
                          f'stroke="#fff" stroke-width="2"/>')

    def upright(self, x, low, high, color, width=1, dash=""):
        self.line([(x, low), (x, high)], color, width, dash)

    def grid(self, ys, xs, numbers=True):
        for v in ys:
            self.parts.append(f'<line x1="{self.box[0]}" x2="{self.size[0] - self.box[1]}" y1="{self.py(v):.1f}" '
                              f'y2="{self.py(v):.1f}" stroke="{RULE if v else SOFT}"/>')
            if numbers:
                self.text(self.box[0] - 6, self.py(v) + 4, f"{v}", SOFT, 10.5, "end")
        for v, words in xs:
            self.text(self.px(v), self.size[1] - self.box[3] + 16, words, SOFT, 10.5, "middle")

    def save(self, file):
        w, h = self.size
        FIGURES.mkdir(exist_ok=True)
        (FIGURES / file).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="IBM Plex Sans, Segoe UI, '
            f'Helvetica, Arial, sans-serif" role="img" aria-label="{self.label}">\n<rect width="{w}" height="{h}" '
            f'fill="#fff"/>\n' + "\n".join(self.parts) + "\n</svg>\n", encoding="utf-8", newline="\n")


def week_by_week(record, first, after, until, step=7):
    """How many events of a period were on record, week by week, since the period began."""
    days = list(range(first, until, step)) + [until]
    return [((d - first) / MONTH, record.count(first, after, d)) for d in days]


def incidents():
    record = aiid()
    c = Chart(700, 372, 40, 70, 34, 40, (0, 60), (0, 700),
              "Incidents of each year on record, by months since the year began. Every line keeps climbing after "
              "its December. 2026 stands at 376, above 2025 at the same age, and is expected to pass 500")
    c.grid(range(0, 701, 100), [(m, f"{m}") for m in range(0, 61, 12)])
    c.text(c.px(30), c.size[1] - 6, "Months since the year began", SOFT, 10.5, "middle")
    c.text(4, 14, "Incidents of that year in the database", INK, 11.5, bold=True)
    c.upright(12, 0, 700, SOFT, 1, "2 3")
    c.text(c.px(12), 28, "31 December", SOFT, 10.5, "middle")
    shown = {2022: PALE, 2023: "#93a1af", 2024: SOFT, 2025: BLUE, 2026: ORANGE}
    ends = {}
    for year, color in shown.items():
        first, after = month_start(year, 1), month_start(year + 1, 1)
        points = week_by_week(record, first, after, record.last)
        c.line(points, color, 3 if year >= 2025 else 2)
        ends[year] = points[-1]
    first = month_start(2026, 1)
    ahead = [day(f"2027-{m:02d}-21") for m in range(1, 13)]
    c.line([ends[2026]] + [((t - first) / MONTH, expected(record, 2026, record.last, t)) for t in ahead], ORANGE, 2, "3 5")
    last = [r for r in read("forecast.csv", RESULTS) if r["year"] == "2026"][-1]
    x = (day(last["on"]) - first) / MONTH
    c.upright(x, int(last["low"]), int(last["high"]), ORANGE, 2)
    c.text(c.px(x) + 8, c.py(int(last["expected"])) - 8, f"{last['expected']} expected in December 2027", INK, 11, bold=True)
    c.text(c.px(x) + 8, c.py(int(last["expected"])) + 6, f"between {last['low']} and {last['high']}", SOFT, 10.5)
    for year, (x, y) in ends.items():
        if year == 2026:
            continue
        c.text(c.px(x) + 6, c.py(y) + 4, f"{year}: {y:.0f}", INK, 11, bold=year == 2025)
    c.text(c.px(ends[2026][0]) - 8, c.py(ends[2026][1]) - 8, "2026: 376", INK, 11, "end", True)
    printed = {int(r["edition"]) - 1: int(r["bar"]) for r in read("ai_index.csv") if int(r["edition"]) == int(r["year"]) + 1}
    read_on = {2023: "2024-01-23", 2024: "2025-02-09", 2025: "2026-01-28"}
    for year, n in printed.items():
        x = (day(read_on[year]) - month_start(year, 1)) / MONTH
        c.dot(x, n, INK)
        c.text(c.px(x) + 8, c.py(n) + (-13 if year == 2023 else 14), f"{n} printed", INK, 10.5)
    c.dot(*ends[2026], ORANGE)
    c.save("incidents.svg")


def causes():
    """Two panels on one scale: what the AI system caused, and what a person caused."""
    age = 12 * 354 / 365.25
    whole, right = [
        (Chart(700, 330, a, b, 54, 40, (0, 24), (0, 350),
               "Incidents of 2025 and 2026 on record, by months since the year began. Those caused by the AI system: 154 in "
               "2026, against 97 in 2025 at the same age and 156 now. Those caused by a person: 220, against 235 and 323"), who, words)
        for a, b, who, words in ((40, 376, "AI", "Caused by the AI system"), (392, 24, "Human", "Caused by a person"))]
    for c, who, words in (whole, right):
        record = aiid(lambda r: r["caused_by"] == who)
        c.grid(range(0, 351, 50), [(m, f"{m}") for m in range(0, 25, 6)], numbers=who == "AI")
        c.text(c.box[0], 40, words, INK, 11.5, bold=True)
        c.upright(age, 0, 340, SOFT, 1, "2 3")
        c.text(c.px(age) - 6, c.py(328), "21 December", SOFT, 10.5, "end")
        lines = {y: week_by_week(record, month_start(y, 1), month_start(y + 1, 1), record.last) for y in (2025, 2026)}
        c.line(lines[2025], BLUE, 3)
        c.line(lines[2026], ORANGE, 3)
        then = record.count(month_start(2025, 1), month_start(2026, 1), record.last - 365)
        c.dot(age, then, BLUE)
        c.dot(*lines[2026][-1], ORANGE)
        c.dot(*lines[2025][-1], BLUE)
        # the higher of the two goes above and to the left, the lower one below and to the right
        for year, n in ((2025, then), (2026, lines[2026][-1][1])):
            above = n == max(then, lines[2026][-1][1])
            c.text(c.px(age) + (-9 if above else 9), c.py(n) + (-8 if above else 16), f"{year}: {n:.0f}", INK, 11,
                   "end" if above else "start", year == 2026)
        c.text(c.px(lines[2025][-1][0]) - 2, c.py(lines[2025][-1][1]) - 10, f"2025, a year later: {lines[2025][-1][1]:.0f}", INK, 11, "end")
    c = whole[0]
    c.text(4, 14, "Incidents of that year in the database", INK, 11.5, bold=True)
    c.text(350, c.size[1] - 6, "Months since the year began", SOFT, 10.5, "middle")
    c.parts += right[0].parts
    c.save("causes.svg")


def what_agents_do():
    """Two panels: the incidents that had already happened each day, and the ones that were known."""
    first, until = month_start(2026, 1), day("2026-12-21")
    found, june = agents.incidents(), day("2026-06-30") - first
    panels = [(Chart(700, 330, a, b, 54, 40, (0, until - first), (0, 50),
                     "Incidents of 2026 that an AI agent did by itself. By the end of June 12 had happened that are now in the "
                     "AI Incident Database, which had none of them on record. In Rogue AI Tracker, 23 had happened and none "
                     "had been reported"), key, words)
              for a, b, key, words in ((40, 376, (agents.DATABASE, "an AI after its own goals"), "AI Incident Database"),
                                       (392, 24, (agents.TRACKER, "started by the agent"), "Rogue AI Tracker"))]
    for c, key, words in panels:
        rows = [(day(h) - first, day(k) - first) for h, k in found[key]]
        c.grid(range(0, 51, 10), [(month_start(2026, m) - first, name) for m, name in
                                  ((1, "Jan"), (4, "Apr"), (7, "Jul"), (10, "Oct"))], numbers=c is panels[0][0])
        c.text(c.box[0], 40, words, INK, 11.5, bold=True)
        c.upright(june, 0, 48, SOFT, 1, "2 3")
        c.text(c.px(june) - 6, c.py(46), "30 June", SOFT, 10.5, "end")
        for which, color in ((0, BLUE), (1, ORANGE)):
            steps, n = [(0, 0)], 0
            for t in sorted(r[which] for r in rows if r[which] <= until - first):
                steps += [(t, n), (t, n + 1)]
                n += 1
            c.line(steps + [(until - first, n)], color, 3)
            then = sum(r[which] <= june for r in rows)
            c.dot(june, then, color)
            c.text(c.px(june) - 9, c.py(then) - 8, f"{then}", INK, 12, "end", True)
        c.text(c.px(until - first), c.py(len(rows)) - 8, f"{len(rows)}", INK, 12, "end", True)
    c = panels[0][0]
    c.text(4, 14, "Incidents of 2026 that an AI agent did by itself", INK, 11.5, bold=True)
    for x, color, words in ((440, BLUE, "had already happened"), (590, ORANGE, "were known")):
        c.parts.append(f'<rect x="{x}" y="8.5" width="16" height="3" rx="1.5" fill="{color}"/>')
        c.text(x + 21, 14, words, INK, 11)
    c.text(350, c.size[1] - 6, "2026", SOFT, 10.5, "middle")
    c.parts += panels[1][0].parts
    c.save("agents.svg")


def decisions():
    copies = court_copies()
    age = max(copies) - month_start(2026, 10)
    c = Chart(700, 330, 40, 86, 34, 40, (0, 455), (0, 520),
              "Court decisions of each quarter on the list, by days since the quarter began. At 85 days the last quarter "
              "of 2026 has 194 and the one before had about 277. All of them kept climbing for more than a year")
    c.grid(range(0, 501, 100), [(m, f"{m}") for m in range(0, 421, 60)])
    c.text(c.px(227), c.size[1] - 6, "Days since the quarter began", SOFT, 10.5, "middle")
    c.text(4, 14, "Decisions of that quarter on the list", INK, 11.5, bold=True)
    c.upright(age, 0, 520, SOFT, 1, "2 3")
    c.text(c.px(age), 28, f"{age} days", SOFT, 10.5, "middle")
    colors = {(2025, 10): PALE, (2026, 1): "#93a1af", (2026, 4): SOFT, (2026, 7): BLUE, (2026, 10): ORANGE}
    for (year, month), color in colors.items():
        recent = (year, month) >= (2026, 7)
        points = climb(copies, year, month)
        c.line(points, color, 3 if recent else 2)
        x, y = points[-1]
        c.dot(x, y, color)
        c.text(c.px(x) + 8, c.py(y) + (18 if month == 4 else 4), f"{name(year, month)}: {y}", INK, 11, bold=recent)
    then = at_age(climb(copies, 2026, 7), age)
    c.dot(age, then, BLUE)
    c.text(c.px(age) + 9, c.py(then) + 6, f"about {then:.0f}", INK, 11, bold=True)
    c.save("decisions.svg")


def guesses():
    rows = read("backtest.csv", RESULTS)
    c = Chart(700, 330, 40, 118, 34, 40, (0, len(rows) - 1), (0, 500),
              "Twelve-month counts as read, as guessed with the curve, and as they were a year later. The guess fails in "
              "2022 and the first half of 2023, and follows the later count after that")
    ticks = [(i, r["period_end"][:4]) for i, r in enumerate(rows) if r["period_end"][5:7] == "12"]
    c.grid(range(0, 501, 100), [(i, f"Dec {y}") for i, y in ticks])
    c.text(c.px((len(rows) - 1) / 2), c.size[1] - 6, "Twelve months ending in", SOFT, 10.5, "middle")
    c.text(4, 14, "Incidents of the last twelve months", INK, 11.5, bold=True)
    c.text(c.px(9), c.py(278), "The editors were still", SOFT, 10.5, "middle")
    c.text(c.px(9), c.py(278) + 14, "filling in old years", SOFT, 10.5, "middle")
    for key, color, width, words in (("as_read", PALE, 2, "As read"), ("curve", ORANGE, 2, "Guess that day"),
                                     ("a_year_later", BLUE, 3, "A year later")):
        points = [(i, float(r[key])) for i, r in enumerate(rows)]
        c.line(points, color, width)
        x, y = points[-1]
        shift = {"curve": 14, "a_year_later": -4}.get(key, 4)
        c.dot(x, y, color, 4)
        c.text(c.px(x) + 8, c.py(y) + shift, f"{words}: {y:.0f}", INK, 11, bold=key == "a_year_later")
    c.save("guesses.svg")


if __name__ == "__main__":
    incidents()
    causes()
    what_agents_do()
    decisions()
    guesses()
