"""University of Sydney RTP international: stipend scholarship plus the 100% fee offset awarded with it."""

from builders import money_at, percent_at, scholarship_fact, scope_fact
from facts import ScholarshipIdentity

SOURCE_ID = "src-au-sydney-rtp-international"
SCHOLARSHIP = ScholarshipIdentity("au-sydney-rtp-international",
                                  "RTP Stipend Scholarship and Fee Offset (international)", "University of Sydney", "AU")
EXPECTED = ("scholarship",)


def extract(page):
    stipend = page.index(r"^RTP Stipend Scholarship$")
    amount = page.index(r"\$[\d,]+ p\.a\. stipend", stipend)
    research = page.index(r"^Commencing or enrolled in a higher degree by research$", stipend)
    competitive = page.index(r"^Competitively awarded$", stipend)
    offset = page.index(r"^RTP Fee Offset$", amount)
    fees = page.index(r"^100% tuition fees for up to \d+ research periods\.$", offset)
    money = money_at(page, amount)
    return [
        scholarship_fact(page, stipend, stipend + 1, "International", international_eligible=True),
        scope_fact(page, research, research, "research", "au-sydney", ["phd"]),
        scholarship_fact(page, competitive, competitive, "Competitively", competitive=True),
        # A bare "$" means AUD is assumed.
        scholarship_fact(page, amount, amount, money.printed, assumed=money.currency is None,
                         stipend_amount=money.amount, stipend_period="year",
                         currency=money.currency or "AUD"),
        scholarship_fact(page, fees, fees, "%", tuition_percent=percent_at(page, fees),
                         award_period="Up to 14 research periods (tuition fee offset)"),
    ]
