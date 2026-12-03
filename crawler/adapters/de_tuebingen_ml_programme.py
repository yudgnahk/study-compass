"""Tuebingen MSc Machine Learning: name and duration (no ECTS total on the page)."""

from builders import name_fact
from facts import Fact, Identity

SOURCE_ID = "src-de-tuebingen-ml-programme"
IDENTITY = Identity("de-tuebingen-master-ml-2027", "University of Tuebingen", "DE", "master",
                    ("AI", "Computer Science"), "2027")
EXPECTED = ("name", "duration_months")
MONTHS_PER_SEMESTER = 6


def extract(page):
    subject = page.index(r"^Study Subject$")
    length = page.index(r"^Length of Course$", subject)
    count = int(page.lines[length + 1].split()[0])
    return [
        name_fact(page, subject, page.lines[subject + 1], None, last=subject + 1),
        Fact("duration_months", count * MONTHS_PER_SEMESTER, page.excerpt(length, length + 1, "semesters"), None),
    ]
