"""TU Darmstadt master's application window for AI and ML; only the summer-semester window printed with a year."""

import re

from adapters.de_tuda_aiml_programme import IDENTITY
from builders import intake_fact
from facts import ExtractionError

SOURCE_ID = "src-de-tuda-master-deadlines"
EXPECTED = ("intake",)
ROW = r"^Artificial Intelligence and Machine Learning$"
END_RE = re.compile(r"[–-]\s*(\d{2})\.(\d{2})\.(\d{2})\*?$")


def extract(page):
    notice = page.index(r"^The online application for the summer semester \d{4} will be open")
    year = re.search(r"summer semester (\d{4})", page.lines[notice])[1]
    row = page.index(ROW, page.index(r"^Degree Programme$"))
    window = page.index(END_RE.pattern, row, row + 6)
    day, month, short = END_RE.search(page.lines[window]).groups()
    if f"20{short}" != year:
        raise ExtractionError("deadline year differs from the announced semester")
    return [intake_fact(page, IDENTITY.id, "spring", key="application_deadline", value=f"{year}-{month}-{day}",
                        first=row, last=window, token=page.lines[window].split()[-1], year=None)]
