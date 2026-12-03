"""Radboud MSc AI (Human Centered Intelligent Systems): name and the non-EU/EEA September deadline."""

from builders import intake_fact, name_fact
from facts import Identity
from parsing import parse_date

SOURCE_ID = "src-nl-radboud-hcis-admission"
IDENTITY = Identity("nl-radboud-master-ai-hcis-2027", "Radboud University", "NL", "master",
                    ("Artificial Intelligence",), "2027")
EXPECTED = ("name", "intake")


def extract(page):
    name = page.index(r"^Human Centered Intelligent Systems$")
    # Only the non-EU/EEA route shows a scholarship deadline; the excerpt itself does not name the route.
    scholarship = page.index(r"^Application deadline with scholarship$")
    deadline = page.index(r"^Application deadline$", scholarship - 3, scholarship)
    period = page.index(r"^Application period$", deadline - 6, deadline)
    value = parse_date(page.lines[deadline + 1])
    return [
        name_fact(page, name, "Human Centered Intelligent Systems", None),
        intake_fact(page, IDENTITY.id, "sep", key="application_deadline", value=value, first=period,
                    last=deadline + 1, token=page.lines[deadline + 1].split()[0], year=None),
    ]
