"""University of Mannheim non-EU tuition (Baden-Wuerttemberg rule: per semester, no academic-year label)."""

from adapters.de_mannheim_mmds import IDENTITY
from builders import tuition_fact

SOURCE_ID = "src-de-mannheim-tuition-international"
EXPECTED = ("tuition",)


def extract(page):
    fee = page.index(r"in the amount of [\d,]+ euros per semester")
    return [tuition_fact(page, fee, basis="per_semester", year=None, after=r"in the amount of")]
