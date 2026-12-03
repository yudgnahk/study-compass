"""Massey Master of Finance: name, duration, credits and Student Services Fee (tuition and deadlines are shared pages)."""

from builders import credits_fact, duration_fact, name_fact, other_fee_fact
from facts import Identity
from parsing import parse_money

SOURCE_ID = "src-nz-massey-mfin-programme"
IDENTITY = Identity("nz-massey-master-finance-2027", "Massey University", "NZ", "master", ("Finance",), "2027")
EXPECTED = ("name", "duration_months", "credits", "other_fee")
FEE_LABEL = "Student Services Fee, on-campus, 120 credits full-time"


def extract(page):
    duration = page.index(r"^Time to complete$")
    credits = page.index(r"^\d+ credits$", page.index(r"^Credit summary$"))
    fee = page.index(r"^The estimates do not include the Student Services Fee\.")
    amount = parse_money(page.lines[fee].split("on-campus", 1)[0].split("This fee is", 1)[1])
    return [
        name_fact(page, 0, page.lines[0].split(" – ")[0], None),
        duration_fact(page, duration + 1, None),
        credits_fact(page, credits, None),
        other_fee_fact(page, fee, label=FEE_LABEL, amount=amount.amount, currency="NZD", token=amount.printed),
    ]
