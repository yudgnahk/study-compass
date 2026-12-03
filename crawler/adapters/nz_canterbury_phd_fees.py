"""University of Canterbury PhD: international fee estimate (a subject-dependent range; only the lower bound is stored)."""

from builders import credits_fact, name_fact, tuition_fact
from facts import Identity

SOURCE_ID = "src-nz-canterbury-phd-intl-fees"
IDENTITY = Identity("nz-canterbury-phd-general-2027", "University of Canterbury", "NZ", "phd",
                    ("General",), "2027")
EXPECTED = ("name", "tuition")


def extract(page):
    phd = page.index(r"^Doctor of Philosophy \(PhD\)$")
    fee = page.index(r"^2027 annual fee estimate: ", phd, phd + 6)
    return [
        name_fact(page, phd, "Doctor of Philosophy (PhD)", None),
        credits_fact(page, phd + 2, None),
        # Range "$9,084 - $10,940" and bare "$": lower bound, NZD assumed, so never verified.
        tuition_fact(page, fee, basis="per_year", year="2027", assumed_currency="NZD", assumed_basis=True,
                     after="annual fee estimate:"),
    ]
