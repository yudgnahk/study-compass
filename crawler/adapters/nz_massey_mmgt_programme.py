"""Massey Master of Management: same page layout as the Master of Finance page."""

from adapters.nz_massey_mfin_programme import EXPECTED, extract  # noqa: F401
from facts import Identity

SOURCE_ID = "src-nz-massey-mmgt-programme"
IDENTITY = Identity("nz-massey-master-management-2027", "Massey University", "NZ", "master", ("Management",), "2027")
