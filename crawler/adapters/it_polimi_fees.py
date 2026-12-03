"""PoliMi Laurea Magistrale: EUR 3,943.04 is the 2026/27 maximum ISEE band, so it is unverified and carries no year."""

from builders import name_fact, tuition_fact
from facts import Identity

SOURCE_ID = "src-it-polimi-lm-fees"
IDENTITY = Identity("it-polimi-master-general-2027", "Politecnico di Milano", "IT", "master", ("General",), "2027")
EXPECTED = ("name", "tuition")


def extract(page):
    year_line = page.index(r"^You are a future student of the \d{4}/\d{4} academic year$")
    maximum = page.index(r"up to a maximum of €$", year_line)
    return [
        name_fact(page, 0, "Laurea Magistrale", None),
        tuition_fact(page, maximum + 1, basis="per_year", year=None,
                     assumed_currency="EUR", first=maximum, last=maximum + 1),
    ]
