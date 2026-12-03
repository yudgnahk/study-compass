"""Massey Master of Information Sciences: duration, credits, 2027 international fee for 120 credits, Student Services Fee."""

from builders import credits_fact, duration_fact, name_fact, other_fee_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of, parse_money

SOURCE_ID = "src-nz-massey-minfsc-programme"
IDENTITY = Identity("nz-massey-master-infsc-2027", "Massey University", "NZ", "master",
                    ("Information Technology",), "2027")
EXPECTED = ("name", "duration_months", "credits", "tuition", "other_fee")
FEE_LABEL = "Student Services Fee, on-campus, 120 credits full-time"


def extract(page):
    structure = page.index(r"^If you study full-time you can complete the Master of Information Sciences in")
    credits = page.index(r"^\d+ credits$", page.index(r"^Credit summary$"))
    fees = page.index(r"^\d{4} tuition fees$")
    intl = page.index(r"^International students: \$", fees)
    services = page.index(r"^The estimates do not include the Student Services Fee\.", intl)
    amount = parse_money(page.lines[services].split("on-campus", 1)[0].split("This fee is", 1)[1])
    return [
        name_fact(page, 0, page.lines[0].split(" – ")[0], None),
        duration_fact(page, structure, None),
        credits_fact(page, credits, None),
        # The fee is for 120 credits of full-time study and the page says "New Zealand dollars" a line later.
        tuition_fact(page, intl, basis="per_credits", credits=120, year=academic_year_of(page.lines[fees]),
                     assumed_currency="NZD", first=fees, last=intl, after="International students:"),
        other_fee_fact(page, services, label=FEE_LABEL, amount=amount.amount, currency="NZD", token=amount.printed),
    ]
