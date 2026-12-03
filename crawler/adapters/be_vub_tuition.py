"""VUB non-EEA tuition 2027-28 (PDF table): MSc Computer Science as fixed amount plus per-ECTS, stated for 60 ECTS."""

from builders import name_fact, note_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of

SOURCE_ID = "src-be-vub-tuition-non-eer-2027-28"
IDENTITY = Identity("be-vub-master-cs-2027", "Vrije Universiteit Brussel", "BE", "master", ("Computer Science",),
                    "2027")
EXPECTED = ("name", "tuition", "tuition_note")
ROW = r"^Msc in Applied Sciences and Engineering: Computer Science EN "
NAME = "MSc in Applied Sciences and Engineering: Computer Science"


def extract(page):
    year_line = page.index(r"^non-EER students . Academic year \d{4}-\d{4}$")
    year = academic_year_of(page.lines[year_line])
    track2 = page.index(r"^TRACK 2$", year_line)
    row = page.index(ROW, track2)
    mind = page.index(r"^• Master Mind scholarships", row)
    icp = page.index(r"^• ICP scholarships", mind)
    return [
        name_fact(page, row, NAME, year),
        tuition_fact(page, row, basis="per_credits", credits=60, year=year, after=r"€ 80 "),
        note_fact(page, mind, icp, "ICP",
                  "Non-EEA rate: EUR 1,500 fixed + EUR 80 per ECTS (EUR 6,300 for 60 ECTS). The EEA rate applies "
                  "to Master Mind, VLIR-UOS, BTC and ICP scholarship holders (ICP lists Vietnam)"),
    ]
