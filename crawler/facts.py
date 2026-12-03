"""Leaf types shared by adapters and the pipeline; no imports from the rest of the crawler."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

EXCERPT_MAX_WORDS = 25
SCHOLARSHIP_FIELD = "scholarship"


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
class ScholarshipIdentity:
    """Scholarship fields that are not crawled; the award itself must come from the page."""

    id: str
    name: str
    university: str
    country: str


@dataclass(frozen=True)
class Fact:
    """One value parsed from a page. `assumed` marks a part the page does not state (never verifiable).

    field is a programme field, "duration_range", "tuition", "tuition_range", "tuition_note", "other_fee",
    "intake" or "scholarship" (value: a dict of Scholarship attributes whose first key names the evidence path).
    `printed` is the amount as printed when `tuition_raw` has an included fee taken out.
    """

    field: str
    value: Any
    excerpt: str
    academic_year: str | None = None
    assumed: bool = False
    printed: float | None = None


@dataclass(frozen=True)
class ProgrammeEntry:
    """One programme read from a shared source; `extract(page)` returns facts for this programme only."""

    identity: Identity
    expected: tuple[str, ...]
    extract: Callable[[Any], list[Fact]]


@dataclass(frozen=True)
class ScholarshipEntry:
    """One scholarship read from a shared source; `extract(page)` returns its scholarship facts only."""

    identity: ScholarshipIdentity
    expected: tuple[str, ...]
    extract: Callable[[Any], list[Fact]]
