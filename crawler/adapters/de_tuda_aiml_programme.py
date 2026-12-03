"""TU Darmstadt MSc Artificial Intelligence and Machine Learning: name and duration (no ECTS or fee on the page)."""

from builders import name_fact
from facts import Fact, Identity

SOURCE_ID = "src-de-tuda-aiml-programme"
IDENTITY = Identity("de-tuda-master-aiml-2027", "Technical University of Darmstadt", "DE", "master",
                    ("AI", "Computer Science"), "2027")
EXPECTED = ("name", "duration_months")
MONTHS_PER_SEMESTER = 6


def extract(page):
    degree = page.index(r"^Master of Science; language: English$")
    semesters = page.index(r"^Semesters$", degree)
    count = int(page.lines[semesters + 1])
    return [
        name_fact(page, degree - 1, page.lines[degree - 1], None, last=degree),
        Fact("duration_months", count * MONTHS_PER_SEMESTER,
             page.excerpt(semesters, semesters + 1, page.lines[semesters + 1]), None),
    ]
