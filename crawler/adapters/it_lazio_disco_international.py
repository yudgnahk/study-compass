"""Lazio DiSCo FAQ for international students (Italian page): ISEEUP means test, ISEEUP and residence-permit deadlines."""

from adapters.it_lazio_disco_borsa import SCHOLARSHIP  # noqa: F401  (same scholarship record as the amounts page)
from builders import deadline_entry, scholarship_fact
from facts import ExtractionError
from parsing import parse_date

SOURCE_ID = "src-it-lazio-disco-international-faq"
EXPECTED = ("scholarship",)
MONTHS_IT = {"gennaio": "January", "febbraio": "February", "dicembre": "December"}


def _date(text):
    for it, en in MONTHS_IT.items():
        text = text.replace(it, en)
    found = parse_date(text)
    if found is None:
        raise ExtractionError("date not parseable")
    return found


def extract(page):
    iseeup = page.index(r"^è l.Indicatore della Situazione Economica Equivalente Parificato")
    due = page.index(r"^entro il termine perentorio del \d{1,2} \w+ \d{4}$", iseeup)
    permit = page.index(r"^Se sei un cittadino extra-UE", due)
    valid = page.index(r"^Se hai già un permesso valido:$", permit)
    return [
        scholarship_fact(page, iseeup, iseeup, "Parificato", eligibility_text=(
            "Means-tested: the ISEEUP replaces the ISEE when the student's household lives or has income outside "
            "Italy")),
        scholarship_fact(page, due, due, "dicembre",
                         deadlines=[deadline_entry(_date(page.lines[due].rsplit("del ", 1)[1]), "ISEEUP signature")]),
        scholarship_fact(page, permit, permit, "extra-UE", international_eligible=True),
        scholarship_fact(page, valid, valid + 3, "febbraio",
                         deadlines=[deadline_entry(_date(page.lines[valid + 2]), "Residence permit upload")]),
    ]
