"""TUM MSc Robotics, Cognition, Intelligence (German page): name, duration and credits; no fee or dated deadline."""

from builders import credits_fact, name_fact
from facts import Fact, Identity

SOURCE_ID = "src-de-tum-rci-programme"
IDENTITY = Identity("de-tum-master-rci-2027", "Technical University of Munich", "DE", "master",
                    ("AI", "Robotics"), "2027")
EXPECTED = ("name", "duration_months", "credits")
MONTHS_PER_SEMESTER = 6


def extract(page):
    degree = page.index(r"^Master of Science \(M\.Sc\.\)$")
    duration = page.index(r"^Regelstudienzeit$", degree)
    credits = page.index(r"^Credits:$", duration)
    semesters = int(page.lines[duration + 1].strip(": ").split()[0])
    return [
        name_fact(page, degree - 1, page.lines[degree - 1], None, last=degree),
        Fact("duration_months", semesters * MONTHS_PER_SEMESTER,
             page.excerpt(duration, duration + 1, "Semester"), None),
        credits_fact(page, credits, None, last=credits + 1),
    ]
