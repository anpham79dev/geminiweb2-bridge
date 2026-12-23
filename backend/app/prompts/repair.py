"""Prompt asking for invalid JSON to be fixed."""

from .shared import ONLY_JSON


def repair_prompt(error: str) -> str:
    return f"""\
The previous JSON could not be used because:
{error}

Fix exactly the errors above, keep everything else unchanged and return the entire JSON.
{ONLY_JSON}
"""
