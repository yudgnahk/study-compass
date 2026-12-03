"""Saarland University MSc Data Science and Artificial Intelligence: name, duration, credits and the no-tuition note."""

from builders import name_fact, note_fact
from facts import ExtractionError, Fact, Identity

SOURCE_ID = "src-de-saarland-dsai-programme"
IDENTITY = Identity("de-saarland-master-dsai-2027", "Saarland University", "DE", "master",
                    ("AI", "Data Science"), "2027")
EXPECTED = ("name", "duration_months", "credits")
MONTHS_PER_SEMESTER = 6


def extract(page):
    credits = page.index(r"^The master's programme comprises \d+ CP:$")
    period = page.index(r"^Standard period of study$")
    count = int(page.lines[period + 1].split()[0])
    total = int(page.lines[credits].split()[4])
    fees = page.index(r"^Tuition fees$", period)
    if page.lines[fees + 1] != "Not applicable":
        raise ExtractionError("tuition fee line changed")
    return [
        name_fact(page, 0, page.lines[0].split(" (M.Sc.)")[0], None),
        Fact("duration_months", count * MONTHS_PER_SEMESTER, page.excerpt(period, period + 1, "semesters"), None),
        Fact("credits", total, page.excerpt(credits, credits, str(total)), None),
        note_fact(page, fees, fees + 3, "Tuition", "Programme page: tuition fees not applicable; semester fee applies"),
    ]
