"""University of Otago Global Master's Scholarship: NZ$15,000 cap for listed nationalities on listed taught Master's."""

from adapters.nz_otago_mbus_programme import IDENTITIES
from builders import money_at, scholarship_fact
from facts import ExtractionError, ScholarshipIdentity

SOURCE_ID = "src-nz-otago-global-masters-scholarship"
SCHOLARSHIP = ScholarshipIdentity("nz-otago-global-masters-scholarship", "University of Otago Global Master's Scholarship",
                                  "University of Otago", "NZ")
EXPECTED = ("scholarship",)
ISO = {"Bangladesh": "BD", "China": "CN", "Hong Kong": "HK", "India": "IN", "Indonesia": "ID", "Macau": "MO",
       "Malaysia": "MY", "Singapore": "SG", "South Korea": "KR", "Sri Lanka": "LK", "Taiwan": "TW", "Thailand": "TH",
       "Vietnam": "VN"}


def _nationalities(page, passport, degrees):
    names = page.lines[passport + 1 : degrees]
    unknown = [n for n in names if n not in ISO]
    if not names or unknown:
        raise ExtractionError(f"unmapped nationality: {unknown[:1]}")
    return sorted(ISO[n] for n in names)


def extract(page):
    value = page.index(r"^The total value of the scholarship \(per recipient\) will be \$[\d,]+")
    cap = page.index(r"capped at the full value of the scholarship", value)
    passport = page.index(r"^be an international student with a valid passport from the following list:$")
    degrees = page.index(r"^meet the entry requirements for an eligible taught master’s degree", passport)
    mbus = page.index(r"^Master of Business – all subjects$", degrees)
    campus = page.index(r"^intend to study on campus", degrees)
    tenure = page.index(r"^Tenure of the scholarship will be concurrent with the first 12 months", campus)
    money = money_at(page, value, after="will be ")
    return [
        # "$" is bare (NZD assumed); the rebate is capped at this value.
        scholarship_fact(page, value, cap, money.printed, assumed=money.currency is None, tuition_amount=money.amount,
                         currency=money.currency or "NZD", award_type="tuition_fixed", amount_is_cap=True,
                         amount_levels=["master"]),
        scholarship_fact(page, passport, degrees - 1, "Vietnam", international_eligible=True,
                         eligible_nationalities=_nationalities(page, passport, degrees)),
        scholarship_fact(page, mbus, mbus, "Business", eligible_programme_ids=[i.id for i in IDENTITIES.values()]),
        scholarship_fact(page, campus - 1, campus, "campus",
                         eligibility_text="Normally a New Zealand B grade average in the qualifying degree; must intend "
                                          "to study on campus for the whole programme"),
        scholarship_fact(page, tenure, tenure, "12 months", award_period="First 12 months of the programme"),
    ]
