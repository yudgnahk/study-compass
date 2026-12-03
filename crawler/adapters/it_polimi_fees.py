"""PoliMi Laurea Magistrale: the 2026/27 maximum band (EUR 3,943.04) is what non-EU students without a scholarship pay."""

from builders import name_fact, note_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of

SOURCE_ID = "src-it-polimi-lm-fees"
IDENTITY = Identity("it-polimi-master-general-2027", "Politecnico di Milano", "IT", "master", ("General",), "2027")
EXPECTED = ("name", "tuition", "tuition_note")


def extract(page):
    year_line = page.index(r"^You are a future student of the \d{4}/\d{4} academic year$")
    maximum = page.index(r"up to a maximum of €$", year_line)
    abroad = page.index(r"^international students belonging to the reserved non-EU category", maximum)
    return [
        name_fact(page, 0, "Laurea Magistrale", None),
        tuition_fact(page, maximum, span=2, basis="per_year", year=academic_year_of(page.lines[year_line]),
                     after="maximum of", first=maximum, last=maximum + 1),
        note_fact(page, abroad, abroad, "scholarship",
                  "Maximum band: charged automatically to international students with a foreign first-level degree and no scholarship"),
    ]
