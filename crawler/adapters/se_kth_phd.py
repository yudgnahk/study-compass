"""KTH doctoral studies: four-year PhD; the page states no tuition (salary is not a Programme field)."""

import re

from builders import name_fact
from facts import ExtractionError, Fact, Identity

SOURCE_ID = "src-se-kth-phd-introduction"
IDENTITY = Identity("se-kth-phd-general-2027", "KTH Royal Institute of Technology", "SE", "phd", ("General",), "2027")
EXPECTED = ("name", "duration_months")
YEARS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6}


def extract(page):
    name = page.index(r"^Doctoral studies \(PhD\)$")
    degree = page.index(r"Doctor of Philosophy \((\w+) years of full-time study\)")
    years = YEARS.get(re.search(r"Doctor of Philosophy \((\w+) years", page.lines[degree])[1].lower())
    if years is None:
        raise ExtractionError("PhD duration not parseable")
    return [
        name_fact(page, name, "Doctoral studies (PhD)", None, last=name + 1),
        Fact("duration_months", years * 12, page.excerpt(degree, degree, "Philosophy"), None),
    ]
