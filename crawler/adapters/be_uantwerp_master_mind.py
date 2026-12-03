"""UAntwerp Master Mind scholarship: one-off grant plus EEA tuition rate; names the CS Data Science and AI master."""

from adapters.be_uantwerp_tuition import IDENTITY
from builders import deadline_entry, money_at, name_fact, scholarship_fact
from facts import ScholarshipIdentity
from parsing import academic_year_of, parse_date

SOURCE_ID = "src-be-uantwerp-master-mind"
SCHOLARSHIP = ScholarshipIdentity("be-uantwerp-master-mind", "Master Mind Scholarship (University of Antwerp)",
                                  "University of Antwerp", "BE")
EXPECTED = ("name", "scholarship")
PROGRAMME = "Data Science and Artificial Intelligence"


def extract(page):
    list_head = page.index(r"^You can apply for a Master Mind scholarship to study for one of the following")
    programme = page.index(rf"^{PROGRAMME}$", list_head)
    nationalities = page.index(r"^All nationalities can apply", list_head)
    grant = page.index(r"^The scholarship includes a one-time grant amount", list_head)
    combine = page.index(r"^cannot combine$", grant)
    deadline = page.index(r"^Application deadline: ")
    money = money_at(page, grant, after="grant amount of")
    return [
        name_fact(page, programme, PROGRAMME, academic_year_of(page.lines[list_head])),
        scholarship_fact(page, programme - 3, programme + 3, "Artificial", eligible_programme_ids=[IDENTITY.id]),
        scholarship_fact(page, grant, grant + 1, money.printed, stipend_amount=money.amount, stipend_period="total", currency="EUR",
                         award_type="mixed", amount_levels=["master"],
                         award_period="One-time grant; non-EEA students also pay only the EEA tuition rate "
                                      "(EUR 1,181.40 for 60 credits in 2026-27) for the duration of studies"),
        scholarship_fact(page, nationalities, nationalities + 2, "nationalities", international_eligible=True,
                         eligibility_text="All nationalities except Russian citizens; previous degree from a "
                                          "higher education institution outside Flanders"),
        scholarship_fact(page, combine - 1, combine + 1, "combine",
                         stacking_rules="Cannot be combined with another Flemish Government scholarship or an "
                                        "Erasmus Mundus scholarship"),
        scholarship_fact(page, deadline, deadline, "February",
                         deadlines=[deadline_entry(parse_date(page.lines[deadline].split(": ", 1)[1]))]),
    ]
