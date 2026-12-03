"""Auckland postgraduate international fees 2027 (shared page): the MAI is interfaculty, so no annual estimate."""

from adapters.nz_auckland_mai_programme import IDENTITY  # noqa: F401  (the programme these fees apply to)
from builders import money_at, note_fact, other_fee_fact

SOURCE_ID = "src-nz-auckland-pg-international-fees"
EXPECTED = ("tuition_note", "other_fee")


def extract(page):
    table = page.index(r"^Interfaculty programmes$")
    listed_under = page.index(r"^Interfaculty programmes$", table + 1)
    listed = page.index(r"Master of Artificial Intelligence", listed_under)
    fee = page.index(r"^In \d{4} in addition to the tuition fees, there is a Student Services Fee")
    money = money_at(page, fee, after="estimated at")
    return [
        note_fact(page, listed_under, listed, "Master",
                  "Listed under interfaculty programmes: the page gives no annual fee estimate for them"),
        # A bare "$" on this line; the page's fee tables are in NZ$.
        other_fee_fact(page, fee, label="Student Services Fee, 120 points full-time", amount=money.amount,
                       currency="NZD", token=money.printed),
    ]
