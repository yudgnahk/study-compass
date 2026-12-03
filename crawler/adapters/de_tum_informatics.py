"""TUM MSc Informatics key data. The non-EU fee page gives only a 4,000/6,000 band, so no tuition is taken."""

from builders import credits_fact, name_fact
from facts import Fact, Identity

SOURCE_ID = "src-de-tum-informatics-programme"
IDENTITY = Identity("de-tum-master-informatics-2027", "Technical University of Munich", "DE", "master",
                    ("Computer Science",), "2027")
EXPECTED = ("name", "duration_months", "credits")
MONTHS_PER_SEMESTER = 6


def extract(page):
    name = page.index(r"^Master Informatics$")
    duration = page.index(r"^Standard Duration of Studies$")
    semesters = int(page.lines[duration + 1].split()[-2])
    credits = page.index(r"^Credits:$", duration)
    return [
        name_fact(page, name, "Master Informatics", None, last=name + 2),
        Fact("duration_months", semesters * MONTHS_PER_SEMESTER,
             page.excerpt(duration, duration + 1, f"{semesters} semesters"), None),
        credits_fact(page, credits, None, last=credits + 1),
    ]
