"""Normalised page text: the unit that is hashed and parsed. Fetched text is untrusted data."""

import hashlib
import re
from dataclasses import dataclass

from bs4 import BeautifulSoup, Comment

from facts import EXCERPT_MAX_WORDS, ExtractionError

DROP_TAGS = ("script", "style", "noscript", "template", "svg", "iframe")
_SPACE = re.compile(r"\s+")


def squash(text: str) -> str:
    return _SPACE.sub(" ", text.replace(" ", " ")).strip()


@dataclass(frozen=True)
class Page:
    source_id: str
    url: str
    lines: tuple[str, ...]  # lines[0] is the <title>

    @property
    def text(self) -> str:
        return " ".join(self.lines)

    @property
    def content_hash(self) -> str:
        return hashlib.sha256("\n".join(self.lines).encode()).hexdigest()

    def find(self, pattern: str, start: int = 0, end: int | None = None) -> int | None:
        rx = re.compile(pattern, re.I)
        stop = len(self.lines) if end is None else min(end, len(self.lines))
        return next((i for i in range(max(start, 0), stop) if rx.search(self.lines[i])), None)

    def index(self, pattern: str, start: int = 0, end: int | None = None) -> int:
        found = self.find(pattern, start, end)
        if found is None:
            raise ExtractionError(f"anchor not found: {pattern!r}")
        return found

    def excerpt(self, first: int, last: int, token: str) -> str:
        """Contiguous page text from lines first..last, clipped to the word budget around `token`."""
        words = " ".join(self.lines[first : last + 1]).split(" ")
        if len(words) > EXCERPT_MAX_WORDS:
            pos = next((n for n, w in enumerate(words) if token in w), 0)
            lo = max(0, min(pos - EXCERPT_MAX_WORDS // 2, len(words) - EXCERPT_MAX_WORDS))
            words = words[lo : lo + EXCERPT_MAX_WORDS]
        return " ".join(words)


def to_page(source_id: str, url: str, html: str, selector: str | None = None) -> Page:
    soup = BeautifulSoup(html, "html.parser")
    title = squash(soup.title.get_text()) if soup.title else ""
    for node in soup.find_all(string=lambda s: isinstance(s, Comment)):
        node.extract()
    for tag in soup(DROP_TAGS):
        tag.decompose()
    root = soup.select_one(selector) if selector else soup
    if root is None:
        raise ExtractionError(f"selector not found: {selector!r}")
    lines = [squash(s) for s in root.get_text("\n").split("\n")]
    return Page(source_id, url, tuple([title, *[line for line in lines if line]]))


def text_to_page(source_id: str, url: str, text: str) -> Page:
    """A PDF's extracted text as a Page: blank lines dropped, whitespace squashed, empty title."""
    lines = [squash(line) for line in text.split("\n")]
    return Page(source_id, url, tuple(["", *[line for line in lines if line]]))
