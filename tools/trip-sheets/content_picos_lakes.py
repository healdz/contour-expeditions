"""Anillo de Picos, lakes loop: see content_picos.py. Pick it with CE_CONTENT=content_picos_lakes."""
from content_picos import EMERGENCY_PHONE, PLACEHOLDER, SUPPORT_EMAIL, SUPPORT_PHONE, build  # noqa: F401

globals().update(build("lakes"))
