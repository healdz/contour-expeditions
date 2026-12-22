"""Fishermen's Trail, full trail (Porto Covo to Lagos): see content_fishermens.py. Pick it with CE_CONTENT=content_fishermens_full."""
from content_fishermens import EMERGENCY_PHONE, PLACEHOLDER, SUPPORT_EMAIL, SUPPORT_PHONE, build  # noqa: F401

globals().update(build("full"))
