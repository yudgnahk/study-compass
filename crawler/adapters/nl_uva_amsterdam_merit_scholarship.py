"""UvA Amsterdam Merit Scholarship (Faculty of Science): one stipend-type award for the September 2027 start."""

from builders import scholarship_fact
from facts import ScholarshipIdentity
from parsing import parse_money

SOURCE_ID = "src-nl-uva-amsterdam-merit-scholarship"
SCHOLARSHIP = ScholarshipIdentity("nl-uva-amsterdam-merit-scholarship", "Amsterdam Merit Scholarship (AMS)",
                                  "University of Amsterdam", "NL")
EXPECTED = ("scholarship",)


def extract(page):
    award = page.index(r"^For the September \d{4} start only one Amsterdam Merit Scholarship \(AMS\) of €$")
    waiver = page.index(r"^The scholarship cannot be used as a \(partial\) tuition fee waiver", award)
    nationality = page.index(r"^not have an EU/EEA or Suisse nationality$", waiver)
    full = page.index(r"^not receive a full coverage scholarship", nationality)
    recent = page.index(r"^have completed their previous academic programme", full)
    renewal = page.index(r"^Students who are awarded an AMS are expected to complete", recent)
    amount = parse_money(page.lines[award + 1]).amount
    return [
        # The currency sign ends the line before the number.
        scholarship_fact(page, award, award + 2, page.lines[award + 1], stipend_amount=amount, currency="EUR"),
        scholarship_fact(page, waiver, waiver, "waiver", award_type="stipend"),
        scholarship_fact(page, nationality, nationality, "nationality", international_eligible=True),
        scholarship_fact(page, full, full, "coverage",
                         stacking_rules="Not available with a full coverage scholarship for the same period of study"),
        scholarship_fact(page, recent, recent, "years",
                         eligibility_text="Previous academic programme completed no longer than 3 years ago"),
        scholarship_fact(page, renewal, renewal, "40",
                         renewal_conditions="At least 40 ECTS in the first year to receive the scholarship for the "
                                            "second year"),
    ]
