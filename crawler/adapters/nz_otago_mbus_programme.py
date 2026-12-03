"""University of Otago Master of Business: one programme per subject the fee page prices (shared page, shared name)."""

from functools import partial

from builders import duration_fact
from facts import Fact, Identity, ProgrammeEntry

SOURCE_ID = "src-nz-otago-mbus-programme"
# (subject label as printed, id slug, subjects)
MBUS_SUBJECTS = (
    ("Accounting and Finance", "accounting-finance", ("Business", "Finance", "Accounting")),
    ("Business Analytics", "business-analytics", ("Business", "Business Analytics")),
    ("Finance", "finance", ("Business", "Finance")),
    ("International Business", "international-business", ("Business", "International Business")),
    ("Leadership and Management", "leadership-management", ("Business", "Management")),
    ("Marketing", "marketing", ("Business", "Marketing")),
)
IDENTITIES = {label: Identity(f"nz-otago-master-mbus-{slug}-2027", "University of Otago", "NZ", "master", subjects, "2027")
              for label, slug, subjects in MBUS_SUBJECTS}


def subject_facts(label, page):
    title = page.index(r"^Master of Business \(MBus\)$", page.index(r"^Pick your subject$"))
    chosen = page.index(rf"^{label}$", title, title + 20)
    duration = page.index(r"^Expected full-time duration", page.index(r"^Study level$"))
    name = f"Master of Business (MBus) in {label}"
    return [Fact("name", name, page.excerpt(title, chosen, label)),
            duration_fact(page, duration + 1, None)]


PROGRAMMES = [ProgrammeEntry(i, ("name", "duration_months"), partial(subject_facts, label))
              for label, i in IDENTITIES.items()]
