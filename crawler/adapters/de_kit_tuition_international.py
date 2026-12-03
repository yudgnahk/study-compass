"""KIT non-EU tuition (Baden-Wuerttemberg rule): EUR 1,500 per semester, no academic-year label."""

from adapters.de_kit_informatics_int_programme import IDENTITY
from builders import tuition_fact

SOURCE_ID = "src-de-kit-tuition-international"
EXPECTED = ("tuition",)


def extract(page):
    fee = page.index(r"will have to pay tuition fees in the amount of EUR [\d,]+ per semester")
    return [tuition_fact(page, fee, basis="per_semester", year=None, after=r"in the amount of")]
