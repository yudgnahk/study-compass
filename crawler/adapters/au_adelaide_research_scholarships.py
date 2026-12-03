"""Adelaide University AURS/RTPS research scholarships: stipend plus 100% fee waiver; international eligibility is conditional."""

from builders import percent_at, scholarship_fact, scope_fact
from facts import ScholarshipIdentity

SOURCE_ID = "src-au-adelaide-research-scholarships"
SCHOLARSHIP = ScholarshipIdentity("au-adelaide-aurs-rtps", "Adelaide University Research Scholarships (AURS and RTPS)",
                                  "Adelaide University", "AU")
EXPECTED = ("scholarship",)


def extract(page):
    stipend = page.index(r"^a stipend \(living allowance\)")
    waiver = page.index(r"^an? \d+% tuition fee waiver", stipend)
    scope = page.index(r"^Available in every discipline area to support outstanding candidates pursuing a Doctor of Philosophy")
    competitive = page.index(r"^This competitive scholarship round")
    duration = page.index(r"fee waiver for the standard duration of candidature")
    eligible = page.index(r"you must be a domestic applicant, or an international applicant")
    return [
        scholarship_fact(page, stipend, waiver, "stipend", award_type="mixed"),
        scholarship_fact(page, waiver, waiver, "%", tuition_percent=percent_at(page, waiver)),
        scope_fact(page, scope, scope, "Philosophy", "au-adelaide", ["phd"]),
        scholarship_fact(page, competitive, competitive, "competitive", competitive=True),
        scholarship_fact(page, duration, duration, "4 years",
                         award_period="Fee waiver for the standard candidature (up to 4 years for a PhD)"),
        scholarship_fact(page, eligible, eligible, "domestic",
                         eligibility_text="Competitive rounds: domestic applicants, or international applicants who "
                                          "completed or are completing a relevant Australian or New Zealand "
                                          "qualification"),
    ]
