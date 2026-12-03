"""TU Delft MSc Computer Science: degree, credits and duration."""

from builders import credits_fact, duration_fact, name_fact
from facts import Identity

SOURCE_ID = "src-nl-tudelft-cs-msc-programme"
IDENTITY = Identity("nl-tudelft-master-cs-2027", "Delft University of Technology", "NL", "master",
                    ("Computer Science",), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    degree = page.index(r"^Degree$")
    credits_ = page.index(r"^Credits$", degree)
    return [
        name_fact(page, degree + 1, page.lines[degree + 1], None),
        duration_fact(page, credits_ + 1, None),
        credits_fact(page, credits_ + 1, None),
    ]
