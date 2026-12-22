"""Julian Alps, Triglav Summit trek (6 days): see content_julian.py. Pick it with CE_CONTENT=content_julian_summit."""
from content_julian import EMERGENCY_PHONE, PLACEHOLDER, SUPPORT_EMAIL, SUPPORT_PHONE, build  # noqa: F401

globals().update(build("summit"))
