"""KIT MSc Computer Science (INT): only the name; the deadlines print no year and there is no duration or ECTS."""

from builders import name_fact
from facts import Identity

SOURCE_ID = "src-de-kit-informatics-int-programme"
IDENTITY = Identity("de-kit-master-informatics-int-2027", "Karlsruhe Institute of Technology", "DE", "master",
                    ("Computer Science",), "2027")
EXPECTED = ("name",)


def extract(page):
    profile = page.index(r"^Computer Science M\.Sc\. \(INT")
    return [name_fact(page, profile, page.lines[profile], None)]
