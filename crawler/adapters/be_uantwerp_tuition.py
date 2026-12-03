"""UAntwerp 2027-28 master tuition (shared page): non-EEA fixed amount plus per credit, stated for 60 credits."""

from builders import note_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of

SOURCE_ID = "src-be-uantwerp-tuition-2027-28"
IDENTITY = Identity("be-uantwerp-master-ds-ai-2027", "University of Antwerp", "BE", "master",
                    ("Computer Science", "Data Science", "AI"), "2027")
EXPECTED = ("tuition", "tuition_note")


def extract(page):
    year_line = page.index(r"^Academic year \d{4}-\d{4}")
    year = academic_year_of(page.lines[year_line])
    master = page.index(r"^master, preparatory and bridging programmes, credit contract")
    other = page.index(r"^rate for students with other nationalities", master)
    return [
        # The page states the 60-credit total ("7800 euro for 60 credits"), so it is stored as stated.
        tuition_fact(page, other, basis="per_credits", credits=60, year=year, after=r"\(", first=other - 1),
        note_fact(page, year_line, year_line, "reservation",
                  "Under reservation of Board approval. Non-EEA rate: EUR 1,500 + EUR 105 per credit "
                  "(EUR 7,800 for 60 credits)"),
    ]
