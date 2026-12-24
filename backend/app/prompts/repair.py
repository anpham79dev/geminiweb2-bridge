"""Prompts sent when a reply cannot be used."""

from .shared import ONLY_JSON


def repair_prompt(error: str) -> str:
    return f"""\
The previous JSON could not be used because:
{error}

Fix exactly the errors above, keep everything else unchanged and return the entire JSON.
{ONLY_JSON}
"""


def missing_json_prompt() -> str:
    return f"""\
Your previous reply had no JSON, so nothing was done.

You do not need any tool or file access yourself. A program on the user's machine reads the JSON you write, \
does the work and sends back the results.
Answer the previous request again in the JSON format given earlier in this chat.
{ONLY_JSON}
"""
