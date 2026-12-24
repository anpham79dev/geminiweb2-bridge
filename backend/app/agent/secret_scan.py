"""Remove passwords and keys from text before it is sent to Google."""

import re

REMOVED = "[SECRET REMOVED]"
MIN_WORD_SECRET = 20
# Known key formats, removed whole
KEYS = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)"
    r"|\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"
    r"|\bgh[pousr]_[A-Za-z0-9]{30,}"
    r"|\bgithub_pat_[A-Za-z0-9_]{40,}"
    r"|\bglpat-[A-Za-z0-9_-]{20,}"
    r"|\bsk-[A-Za-z0-9_-]{20,}"
    r"|\b[sr]k_live_[A-Za-z0-9]{20,}"
    r"|\bAIza[0-9A-Za-z_-]{35}"
    r"|\bxox[abeoprs]-[A-Za-z0-9-]{10,}"
    r"|\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    re.DOTALL,
)
# password = "value" and similar: only the value is removed
ASSIGNMENTS = re.compile(
    r"""((?:password|passwd|pwd|secret|api[_-]?key|access[_-]?key|auth[_-]?token|access[_-]?token|private[_-]?key)"""
    r"""\w*["']?\s*(?::|=>?)\s*)(["'])([^"'\s${}<>]{6,})\2""",
    re.IGNORECASE,
)
# scheme://user:password@host
URL_PASSWORDS = re.compile(r"(\b[a-z][a-z0-9+.-]*://[^\s:/@]+:)([^\s@/${}<>]{3,})(@)", re.IGNORECASE)


def remove_secrets(text: str) -> str:
    text = KEYS.sub(REMOVED, text)
    text = ASSIGNMENTS.sub(_remove_value, text)
    return URL_PASSWORDS.sub(rf"\1{REMOVED}\3", text)


def _remove_value(match: re.Match) -> str:
    """Plain words such as password: "Password" are labels, not secrets."""
    name, quote, value = match.groups()
    return match[0] if value.isalpha() and len(value) < MIN_WORD_SECRET else f"{name}{quote}{REMOVED}{quote}"
