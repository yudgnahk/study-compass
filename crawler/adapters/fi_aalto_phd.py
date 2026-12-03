"""Aalto doctoral programme in Science: intake mode only (the page says "free of tuition fees", which can't be stored as zero)."""

from builders import intake_fact, name_fact
from facts import Identity

SOURCE_ID = "src-fi-aalto-doctoral-how-to-apply"
IDENTITY = Identity("fi-aalto-phd-general-2027", "Aalto University", "FI", "phd", ("General",), "2027")
EXPECTED = ("name", "intake")


def extract(page):
    schedules = page.index(r"^Application schedules")
    sci = page.index(r"^Aalto Doctoral Programme in .*\(SCI\)$", schedules)
    mode = page.lines[sci + 1]
    return [
        name_fact(page, sci, page.lines[sci], None),
        *([intake_fact(page, IDENTITY.id, "rolling", key="status", value="rolling", first=sci,
                       last=sci + 2, token="continuous", year=None)] if mode.lower() == "continuous" else []),
    ]
