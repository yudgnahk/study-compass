"""Saarland University fees page: no tuition on a consecutive Master's (semester fee amount is not printed)."""

from adapters.de_saarland_dsai_programme import IDENTITY
from builders import zero_tuition_fact

SOURCE_ID = "src-de-saarland-fees"
EXPECTED = ("tuition",)


def extract(page):
    rule = page.index(r"consecutive Master's degree programme, there are no tuition fees")
    return [zero_tuition_fact(page, rule)]
