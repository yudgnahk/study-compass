"""Aalto doctoral programme in Science: intake mode, and confirmed zero tuition (the page says doctoral studies are free of tuition fees)."""

from builders import intake_fact, name_fact, zero_tuition_fact
from facts import Identity

SOURCE_ID = "src-fi-aalto-doctoral-how-to-apply"
IDENTITY = Identity("fi-aalto-phd-general-2027", "Aalto University", "FI", "phd", ("General",), "2027")
EXPECTED = ("name", "intake", "tuition")


def extract(page):
    schedules = page.index(r"^Application schedules")
    sci = page.index(r"^Aalto Doctoral Programme in .*\(SCI\)$", schedules)
    mode = page.lines[sci + 1]
    free = page.index(r"free of tuition fees", sci)
    return [
        name_fact(page, sci, page.lines[sci], None),
        zero_tuition_fact(page, free),
        *([intake_fact(page, IDENTITY.id, "rolling", key="status", value="rolling", first=sci,
                       last=sci + 2, token="continuous", year=None)] if mode.lower() == "continuous" else []),
    ]
