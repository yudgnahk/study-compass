"""TU Delft PhD tuition: EUR 11,000 per PhD programme (no year label on the page)."""

from builders import name_fact, tuition_fact
from facts import Identity

SOURCE_ID = "src-nl-tudelft-phd-fees-funding"
IDENTITY = Identity("nl-tudelft-phd-general-2027", "Delft University of Technology", "NL", "phd", ("General",), "2027")
EXPECTED = ("name", "tuition")


def extract(page):
    fee = page.index(r"[\d,]+ euros per PhD programme at TU Delft")
    name = page.index(r"^PhD Programme$", fee)
    return [
        name_fact(page, name, "PhD Programme", None, last=name + 1),
        tuition_fact(page, fee, basis="full_programme", year=None, after=r"campus facilities:"),
    ]
