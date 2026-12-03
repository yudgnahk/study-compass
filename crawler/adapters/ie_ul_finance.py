"""UL MSc Finance: 2026-27 full-time fee row; the printed fee includes a student levy, kept out of tuition_raw."""

from builders import name_fact, other_fee_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of, parse_money

SOURCE_ID = "src-ie-ul-pg-taught-fees-2026-27"
IDENTITY = Identity("ie-ul-master-finance-2026", "University of Limerick", "IE", "master", ("Finance",), "2026")
EXPECTED = ("name", "tuition", "other_fee")


def extract(page):
    table = page.index(r"^Postgraduate fees - full-time taught \d{4} - \d{4}$")
    year = academic_year_of(page.lines[table])
    note = page.index(r"^\*fee includes student levy fee of", table)
    levy = parse_money(page.lines[note])
    header = page.index(r"^Non-EU fee\*$", table)
    row = page.index(r"^Masters of Science in Finance$", header)
    return [
        name_fact(page, row, "Masters of Science in Finance", year, last=row + 2),
        tuition_fact(page, row + 2, basis="per_year", year=year, assumed_basis=True, first=row, last=row + 2,
                     less=levy.amount),
        other_fee_fact(page, note, label="Student levy", amount=levy.amount, currency=levy.currency,
                       token=levy.printed),
    ]
