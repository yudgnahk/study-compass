"""Massey 2027 standard-qualification due dates for new international students (the two master's are not selected-entry)."""

from functools import partial

from adapters.nz_massey_mfin_programme import IDENTITY as FINANCE
from adapters.nz_massey_mmgt_programme import IDENTITY as MANAGEMENT
from builders import intake_fact
from facts import ExtractionError, ProgrammeEntry
from parsing import academic_year_of, parse_date

SOURCE_ID = "src-nz-massey-admission-due-dates"
SEMESTERS = (("s1", r"^Semester One and Double Semester$"), ("s2", r"^Semester Two$"))
SELECTED_ENTRY = r"^2027 admission due dates for postgraduate selected-entry qualifications$"


def deadlines(selected_label, identity, page):
    selected = page.index(SELECTED_ENTRY)
    if page.find(rf"^{selected_label}$", selected) is not None:
        raise ExtractionError(f"{selected_label} is selected-entry; standard due dates do not apply")
    heading = page.index(r"^2027 admission due dates for standard qualifications$")
    year = academic_year_of(page.lines[heading])
    facts = []
    for slug, pattern in SEMESTERS:
        label = page.index(pattern, heading, selected)
        intl = page.index(r"^New international students$", label, label + 2)
        date = parse_date(page.lines[intl + 1])
        facts.append(intake_fact(page, identity.id, slug, key="application_deadline", value=date, first=label,
                                 last=intl + 1, token=page.lines[intl + 1].split()[0], year=year))
    return facts


PROGRAMMES = [ProgrammeEntry(FINANCE, ("intake",), partial(deadlines, "Master of Finance", FINANCE)),
              ProgrammeEntry(MANAGEMENT, ("intake",), partial(deadlines, "Master of Management", MANAGEMENT))]
