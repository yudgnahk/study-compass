"""ANU Master of Machine Learning and Computer Vision: Programs and Courses page."""

from builders import duration_fact, name_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of

SOURCE_ID = "src-au-anu-mmlcv-programme"
IDENTITY = Identity("au-anu-master-mlcv-2027", "Australian National University", "AU", "master",
                    ("AI", "Computer Science"), "2027")
EXPECTED = ("name", "duration_months", "tuition")


def extract(page):
    year = academic_year_of(page.lines[page.index(r"^Academic Year$") + 1])
    length = page.index(r"^Length$")
    fee = page.index(r"^Annual indicative fee for international students")
    return [
        name_fact(page, 0, page.lines[0].split(" - ")[0], year),
        duration_fact(page, length + 1, year, last=length + 1),
        tuition_fact(page, fee + 1, basis="per_year", year=year, assumed_currency="AUD", first=fee, last=fee + 1),
    ]
