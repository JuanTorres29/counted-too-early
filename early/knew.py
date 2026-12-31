"""What did they know, and when? The page with the incidents one by one.

    python -m early.knew

It writes site/knew.html from data/cases.csv, which has the days, and data/cases_words.csv, which has the
words of the reports that give them. The page is plain HTML, so it can be read without running anything.
"""
import datetime as dt
import re
import shutil
from collections import Counter
from html import escape
from urllib.parse import quote as percent, urlsplit

from .cases import WHO, found_out_after, told_after
from .data import DATA, day, read
from .news import RESULTS
from .noticed import IN_THE_DATABASE, between

LIVE, SITE = DATA.parent / "live", DATA.parent / "site"
FIRST, LAST = day("2026-03-10"), day("2026-12-10")   # what the line of each incident covers

TOLD = {
    "developer": "told by the company",
    "affected": "told by those who suffered it",
    "operator": "told by those who ran the agent",
    "outsider": "told by somebody else",
}
ABOUT = {"happened": "It happened.", "noticed": "Somebody noticed.", "developer_knew": "The company.", "public": "The public."}
CELL = re.compile(r"^(?:[0-9]{1,2}/[0-9]{1,2}|[A-Z][a-z]+ [0-9]{1,2}):? (?=[A-Z])")   # "6/21 " or "May 5 ", which a timeline keeps apart from its text
SMALL = "zero one two three four five six seven eight nine".split()
SOON = 14   # two weeks
GROUPS = (
    ("The day is public", "In orange, the days in which the company knew and the public did not.",
     lambda c: c["developer_knew"] and not c["that_day"]),
    ("We only know that the company knew by some day", "For example, because it answered about it that day. It may have known long before.",
     lambda c: c["that_day"]),
    ("We have not found when, or whether it knew", "In some of these the company did not answer, or was still looking into it.",
     lambda c: not c["developer_knew"]),
)


def at(text):
    """Where a day goes on the line, in hundredths of its width. A month goes in its middle."""
    return 100 * (day(text if len(text) == 10 else f"{text}-15") - FIRST) / (LAST - FIRST)


def say(text):
    """2026-07-09 as 9 July, and 2026-07 as July."""
    date = dt.date.fromisoformat(text if len(text) == 10 else f"{text}-01")
    return f"{date.day} {date:%B}" if len(text) == 10 else f"{date:%B}"


def spell(n):
    """Small numbers in words, as in the rest of the text."""
    return SMALL[n] if n < len(SMALL) else str(n)


def counted(n):
    return "1 day" if n == 1 else f"{n} days"


def later(days):
    """How long the company took to find out, next to the day on which it did."""
    return "" if days is None else "the same day" if days == 0 else f"{counted(days)} later"


def months():
    """The first day of each month on the line: (its place, its name)."""
    return [(at(f"2026-{m:02d}-01"), f"{dt.date(2026, m, 1):%b}") for m in range(4, 13)]


def line(c):
    """What goes on the line of an incident: first the bars, then the marks in the order of their days."""
    happened, knew, public, sure = c["happened"], c["developer_knew"], c["public"], not c["that_day"]
    bar = lambda kind, a, b: f'<i class="{kind}" style="left:{at(a):.2f}%;width:{at(b) - at(a):.2f}%"></i>'
    mark = lambda kind, a: f'<b class="{kind}" style="left:{at(a):.2f}%"></b>'
    parts, label, wait = [], "", told_after(c)
    if knew and sure:
        parts.append(bar("before", happened, knew))
        if knew < public:
            parts.append(bar("kept", knew, public))
        label = counted(wait) if wait >= 0 else "the public first"
    elif happened:
        parts.append(bar("unknown", happened, knew or public))
    if knew and not sure and knew < public:
        parts.append(bar("kept", knew, public))              # by then it knew, so the public waited at least this much
        label = f"{between(knew, public)} or more"
    marks = [(kind, a) for kind, a in (("did", happened), ("knew", sure and knew), ("told", public)) if a]
    parts += [mark(kind, a) for kind, a in sorted(marks, key=lambda m: at(m[1]))]
    if label:
        parts.append(f'<em style="left:{at(max(knew, public)):.2f}%">{label}</em>')
    return "".join(parts)


def straight_to(address, words):
    """The report opened at those words, in the browsers that can. The others open it at the top."""
    if not words or ".pdf" in address:
        return address
    return f"{address}{'' if '#' in address else '#'}:~:text=" + percent(CELL.sub("", words), safe="").replace("-", "%2D")


def quote(w):
    where = f'<a href="{escape(straight_to(w["address"], w["words"]))}">{escape(urlsplit(w["address"]).netloc.removeprefix("www."))}</a>'
    return f'<li><b>{ABOUT[w["day"]]}</b> ' + (f'<q>{escape(w["words"], quote=False)}</q>, {where}' if w["words"] else f"The day of this report: {where}") + "</li>"


def row(c, words):
    said = {(w["address"], w["words"]) for w in words if w["day"] != "noticed"}
    words = [w for w in words if w["day"] != "noticed" or (w["address"], w["words"]) not in said]
    knew = c["developer_knew"] and (f"by {say(c['developer_knew'])}" if c["that_day"] else say(c["developer_knew"]))
    first = f", {counted(-wait)} before the company knew" if (wait := told_after(c)) is not None and wait < 0 else ""
    days = (("It happened", c["happened"] and say(c["happened"]), ""), ("The company knew", knew, c["earlier"] or later(found_out_after(c))), ("The public knew", say(c["public"]), TOLD[c["told_by"]] + first))
    told = "".join(f"<div><dt>{name}</dt>" + (f"<dd>{when}" + (f" <small>{note}</small>" if note else "") + "</dd>" if when else '<dd class="none">not said</dd>') + "</div>"
                   for name, when, note in days)
    return f"""      <article class="case" id="i{c['incident']}">
        <div><h4>{escape(c['what'], quote=False)}</h4><p class="who">{escape(c['developer'])}. <a href="https://incidentdatabase.ai/cite/{c['incident']}">Incident {c['incident']}</a></p>
          <details><summary>What the reports say</summary><ul class="words">{''.join(map(quote, words))}</ul></details></div>
        <div><div class="line" aria-hidden="true">{line(c)}</div><dl class="days">{told}</dl></div>
      </article>"""


def group(title, note, cases, words):
    axis = "".join(f'<span style="left:{place:.2f}%">{name}</span>' for place, name in months()[:-1])
    rows = "\n".join(row(c, words[c["incident"]]) for c in cases)
    return f'    <div class="group"><h3>{title}: {len(cases)}</h3><p>{note}</p><div class="months" aria-hidden="true">{axis}</div>\n{rows}\n    </div>'


def fill(cases, words):
    """Everything the template asks for."""
    by_incident = {}
    for w in words:
        by_incident.setdefault(w["incident"], []).append(w)
    split = [(title, note, [c for c in cases if belongs(c)]) for title, note, belongs in GROUPS]
    given = split[0][2]
    given.sort(key=told_after, reverse=True)
    for _, _, some in split[1:]:
        some.sort(key=lambda c: c["public"])
    noticed, told = (Counter(c[k] for c in cases) for k in ("noticed_by", "told_by"))
    names = {**WHO, "developer": "The company behind the AI", "unclear": "It is not clear"}
    late = [d for d in map(found_out_after, given) if d > SOON]
    waited = [d for d in map(told_after, given) if d >= 0]
    listed = {r["what"]: r for r in read("noticed_summary.csv", RESULTS)}
    found, told_late, since = (listed[k] for k in ("to discover it, with the three days", "to tell it, with the three days", "to tell it, discovered since"))
    return {
        "ALL": len(cases), "GIVEN": spell(len(given)), "REST": spell(len(cases) - len(given)),
        "SOON": spell(len(given) - len(late)).capitalize(), "LATE": spell(len(late)), "LATE_FROM": min(late), "LATE_TO": max(late), "WAITED": spell(len(waited)), "WAIT_TO": max(waited),
        "ON_LIST_FIRST": spell(sum(c["incident"] in IN_THE_DATABASE.values() for c in given)).capitalize(), "ITSELF": spell(told["developer"]), "OTHERS": len(cases) - told["developer"],
        "LISTED": len(read("openai.csv")), "WHOLE": found["reports"], "LIST_FOUND": f"{float(found['median_days']):g}", "LIST_MONTHS": spell(round(float(told_late["median_days"]) / 30.4)),
        "LIST_NEW": spell(int(since["reports"])), "LIST_NEW_DAYS": f"{float(since['median_days']):g}",
        "GROUPS": "\n".join(group(*g, by_incident) for g in split),
        "WHO": "\n".join(f"      <tr><td>{names[who][0].upper() + names[who][1:]}</td><td>{noticed[who]}</td><td>{told[who]}</td></tr>" for who in WHO),
    }


def page(cases, words):
    text = (LIVE / "knew.html").read_text(encoding="utf-8")
    lines = ", ".join(f"linear-gradient(90deg, transparent calc({p:.2f}% - .5px), var(--line) calc({p:.2f}% - .5px) calc({p:.2f}% + .5px), transparent calc({p:.2f}% + .5px))" for p, _ in months())
    text = text.replace("</style>", f".line {{ --months: {lines}; }}\n</style>", 1)
    for name, value in fill(cases, words).items():
        text = text.replace("{{" + name + "}}", str(value))
    return text


def publish(site=SITE):
    (site / "knew.html").write_text(page(read("cases.csv"), read("cases_words.csv")), encoding="utf-8", newline="\n")
    for name in ("cases.csv", "cases_words.csv"):
        shutil.copy(DATA / name, site / name)


if __name__ == "__main__":
    SITE.mkdir(exist_ok=True)
    shutil.copytree(LIVE / "fonts", SITE / "fonts", dirs_exist_ok=True)
    publish()
    print("site/knew.html")
