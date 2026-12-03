"""University of Mannheim Master in Data Science: programme facts (the fee comes from de_mannheim_tuition)."""

from builders import credits_fact, duration_fact, name_fact
from facts import Identity

SOURCE_ID = "src-de-mannheim-mmds-programme"
IDENTITY = Identity("de-mannheim-master-ds-2027", "University of Mannheim", "DE", "master",
                    ("Data Science",), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    period = page.index(r"^Standard period of study$")
    credits = page.index(r"^ECTS credits$", period)
    return [
        name_fact(page, 0, page.lines[0].split(" | ")[0], None),
        duration_fact(page, period, None, last=period + 1),
        credits_fact(page, credits, None, last=credits + 1),
    ]
