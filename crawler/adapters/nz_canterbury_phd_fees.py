"""University of Canterbury PhD: international fee estimate (a subject-dependent range, stored as a range and never as tuition_raw)."""

from builders import credits_fact, name_fact, range_fact
from facts import Identity
from parsing import academic_year_of

SOURCE_ID = "src-nz-canterbury-phd-intl-fees"
IDENTITY = Identity("nz-canterbury-phd-general-2027", "University of Canterbury", "NZ", "phd",
                    ("General",), "2027")
EXPECTED = ("name", "tuition_range")


def extract(page):
    phd = page.index(r"^Doctor of Philosophy \(PhD\)$")
    fee = page.index(r"^2027 annual fee estimate: ", phd, phd + 6)
    return [
        name_fact(page, phd, "Doctor of Philosophy (PhD)", None),
        credits_fact(page, phd + 2, None),
        # A bare "$" means NZD is assumed, so the range stays unverified.
        range_fact(page, fee, basis="per_year", year=academic_year_of(page.lines[fee]), assumed_currency="NZD",
                   after="annual fee estimate:"),
    ]
