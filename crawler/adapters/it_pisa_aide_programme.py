"""Pisa LM Artificial Intelligence and Data Engineering programme page: name and duration."""

from builders import duration_fact, name_fact
from facts import Identity

SOURCE_ID = "src-it-pisa-aide-programme"
IDENTITY = Identity("it-pisa-master-aide-2027", "University of Pisa", "IT", "master",
                    ("AI", "Data Science"), "2027")
EXPECTED = ("name", "duration_months")


def extract(page):
    duration = page.index(r"^Duration:$")
    return [
        name_fact(page, 0, page.lines[0].split(" ~")[0], None),
        duration_fact(page, duration, None, last=duration + 1),
    ]
