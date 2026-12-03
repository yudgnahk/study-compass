"""Leaf types shared by adapters and the pipeline; no imports from the rest of the crawler."""

from dataclasses import dataclass
from typing import Any

EXCERPT_MAX_WORDS = 25
FACT_FIELDS = ("name", "city", "duration_months", "credits", "tuition", "intakes")


class ExtractionError(Exception):
    """The page did not yield what the adapter expects; the update is rejected."""


@dataclass(frozen=True)
class Identity:
    """Programme fields that are not crawled (SPEC §5); everything else must come from the page."""

    id: str
    university: str
    country: str
    degree_level: str
    subjects: tuple[str, ...]
    academic_year: str


@dataclass(frozen=True)
class Fact:
    """One value parsed from a page. `assumed` marks a part the page does not state (never verifiable)."""

    field: str
    value: Any
    excerpt: str
    academic_year: str | None = None
    assumed: bool = False
