"""Anillo de Picos, vindio loop: see content_picos.py. Pick it with CE_CONTENT=content_picos_vindio."""
from content_picos import EMERGENCY_PHONE, PLACEHOLDER, SUPPORT_EMAIL, SUPPORT_PHONE, build  # noqa: F401

globals().update(build("vindio"))
