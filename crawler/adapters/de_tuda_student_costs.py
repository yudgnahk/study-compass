"""TU Darmstadt student-costs blog: only a generic "most programmes are tuition-free" line, kept as a note."""

from adapters.de_tuda_aiml_programme import IDENTITY
from builders import note_fact

SOURCE_ID = "src-de-tuda-student-costs"
EXPECTED = ("tuition_note",)
NOTE = "The university states most programmes are tuition-free; the page does not name this programme."


def extract(page):
    line = page.index(r"most programmes are tuition-free")
    return [note_fact(page, line, line, "tuition-free", NOTE)]
