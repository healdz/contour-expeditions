"""Fishermen's Trail, alentejo: see content_fishermens.py. Pick it with CE_CONTENT=content_fishermens_alentejo."""
from content_fishermens import EMERGENCY_PHONE, PLACEHOLDER, SUPPORT_EMAIL, SUPPORT_PHONE, build  # noqa: F401

globals().update(build("alentejo"))
