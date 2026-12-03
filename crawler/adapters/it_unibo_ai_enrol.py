"""Bologna LM Artificial Intelligence enrolment page: the programme name (fees and dates live elsewhere)."""

from builders import name_fact
from facts import Identity

SOURCE_ID = "src-it-unibo-ai-how-to-enrol"
IDENTITY = Identity("it-unibo-master-ai-2027", "University of Bologna", "IT", "master", ("AI",), "2027")
EXPECTED = ("name",)


def extract(page):
    head = page.index(r"^Second Cycle Degree/Two Year Master in$")
    return [name_fact(page, head, page.lines[head + 1], None, last=head + 1)]
