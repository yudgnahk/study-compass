"""UCLouvain Master [120] in Computer Science (SINF2M): name, credits and duration; fees come from the shared fee page."""

from builders import credits_fact, duration_fact, name_fact
from facts import Identity

SOURCE_ID = "src-be-uclouvain-sinf2m-programme"
IDENTITY = Identity("be-uclouvain-master-cs-ai-2027", "UCLouvain", "BE", "master",
                    ("Computer Science", "AI"), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    title = page.index(r"^Study programme \d{4}-\d{4}$") + 1
    credits = page.index(r"^\d+ credits$", title)
    return [
        name_fact(page, title, page.lines[title], None),
        credits_fact(page, credits, None),
        duration_fact(page, credits + 1, None),
    ]
