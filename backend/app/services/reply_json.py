"""Read JSON from content pasted from Gemini, shared by all modes."""

import json

from pydantic import ValidationError

MAX_ERRORS = 20


def extract_json(text: str) -> dict:
    """Get the first JSON object, ignoring surrounding text and ``` marks."""
    start = text.find("{")
    if start < 0:
        raise ValueError("no JSON found in the pasted content")
    try:
        value, _ = json.JSONDecoder().raw_decode(text, start)
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON syntax error at line {exc.lineno}, column {exc.colno}: {exc.msg}") from None
    return value


def describe_error(error: ValueError) -> str:
    """Write errors as a list Gemini can read and fix."""
    if not isinstance(error, ValidationError):
        return str(error)
    items = error.errors(include_url=False, include_input=False)
    lines = [f"- {'.'.join(map(str, item['loc'])) or 'root'}: {item['msg']}" for item in items[:MAX_ERRORS]]
    if len(items) > MAX_ERRORS:
        lines.append(f"- and {len(items) - MAX_ERRORS} more errors")
    return "\n".join(lines)
