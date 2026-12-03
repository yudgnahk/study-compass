"""Manaaki New Zealand Scholarships: postgraduate work-experience requirement."""

from adapters.nz_manaaki_eligible_countries import SCHOLARSHIP
from builders import scholarship_fact

SOURCE_ID = "src-nz-manaaki-eligibility-criteria"
EXPECTED = ("scholarship",)


def extract(page):
    work = page.index(r"^Postgraduate applicants must have relevant work experience")
    full = page.index(r"^One year of full-time work experience", work)
    part = page.index(r"^Two years of part-time work experience", full)
    return [
        scholarship_fact(page, full, part, "One year",
                         eligibility_text="Postgraduate applicants need one year of full-time or two years of "
                                          "part-time relevant work experience"),
    ]
