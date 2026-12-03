"""University of Canterbury international postgraduate fee estimates: the 2027 special programme fee per programme."""

from functools import partial

from adapters import nz_canterbury_applied_finance_economics as mafe
from adapters import nz_canterbury_business_management as mbm
from adapters import nz_canterbury_commerce as mcom
from adapters import nz_canterbury_financial_analysis as mfina
from adapters import nz_canterbury_mai as mai
from adapters import nz_canterbury_marketing as mmktg
from builders import tuition_fact
from facts import ProgrammeEntry

SOURCE_ID = "src-nz-canterbury-pg-intl-fee-estimates"
HEADINGS = ((mai, "MAI", "Master of Artificial Intelligence"),
            (mafe, "MAFE", "Master of Applied Finance and Economics"),
            (mbm, "MBM", "Master of Business Management"),
            (mcom, "MCom", "Master of Commerce"),
            (mfina, "MFinA", "Master of Financial Analysis"),
            (mmktg, "MMktg", "Master of Marketing"))


def fee_facts(heading_text, page):
    heading = page.index(rf"^{heading_text}$")
    fee = page.index(r"^2027 Special Programme Fee: ", heading, heading + 4)
    # Bare "$" (NZD assumed) keeps the fee unverified.
    return [tuition_fact(page, fee, basis="full_programme", year="2027", assumed_currency="NZD",
                         first=heading, last=fee, after="Special Programme Fee:")]


PROGRAMMES = [ProgrammeEntry(m.IDENTITY, ("tuition",), partial(fee_facts, rf"{name} \({abbr}\)"))
              for m, abbr, name in HEADINGS]
