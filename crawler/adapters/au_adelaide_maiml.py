"""University of Adelaide Master of AI and Machine Learning: international degree page (year is in the URL)."""

import re

from builders import duration_fact, intake_fact, tuition_fact
from facts import ExtractionError, Fact, Identity
from parsing import MONTHS

SOURCE_ID = "src-au-adelaide-maiml-programme"
IDENTITY = Identity("au-adelaide-master-aiml-2027", "University of Adelaide", "AU", "master",
                    ("AI", "Computer Science"), "2027")
EXPECTED = ("name", "duration_months", "tuition", "intake")
MONTH_LIST = re.compile(r"^(?:%s)(?:,\s*(?:%s))*$" % (("|".join(m.title() for m in MONTHS),) * 2))


def extract(page):
    url_year = re.search(r"/(20\d{2})/", page.url)
    if not url_year:
        raise ExtractionError("academic year not in URL")
    year = url_year.group(1)
    title = re.search(r"Study (.+?) at Adelaide University", page.lines[0])
    if not title:
        raise ExtractionError("programme name not in title")
    note = page.index(r"Fees are based on the total number of units")
    amount = page.index(r"^\$[\d,]+$", note, note + 3)
    start = page.index(r"^Start date$")
    months = page.index(MONTH_LIST.pattern, start)
    duration = page.index(r"^\d+(?:\.\d+)? year\(s\) full-time$", start)
    facts = [
        Fact("name", title.group(1), page.excerpt(0, 0, title.group(1)), None),
        duration_fact(page, duration, None, last=duration),
        tuition_fact(page, amount, basis="per_year", year=year, assumed_currency="AUD", first=amount - 1, last=amount),
    ]
    for name in (m.strip().lower() for m in page.lines[months].split(",")):
        number = MONTHS.index(name) + 1
        facts.append(intake_fact(page, IDENTITY.id, name[:3], key="start_date", value=f"{year}-{number:02d}",
                                 first=months, last=months, token=name.title(), year=None))
    return facts
