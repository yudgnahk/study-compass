"""University of Auckland PhD: doctoral fees page (international PhD students pay the domestic rate)."""

import re

from builders import name_fact, tuition_fact
from facts import Identity

SOURCE_ID = "src-nz-auckland-doctoral-fees"
IDENTITY = Identity("nz-auckland-phd-general-2027", "University of Auckland", "NZ", "phd", ("General",), "2027")
EXPECTED = ("name", "tuition")


def extract(page):
    sentence = page.index(r"The \d{4} PhD tuition fee is NZ\$[\d,.]+ per annum")
    year = re.search(r"The (\d{4}) PhD tuition fee", page.lines[sentence]).group(1)
    table = page.index(rf"^International fees {year}$")
    phd = page.index(r"^Doctor of Philosophy \(PhD\)$", table)
    return [
        name_fact(page, phd, "Doctor of Philosophy (PhD)", year, last=phd + 1),
        tuition_fact(page, sentence, basis="per_year", year=year, after="PhD tuition fee is"),
    ]
