"""Read JSON from content pasted from Gemini, shared by all modes."""

import json
import re

from pydantic import ValidationError

MAX_ERRORS = 20
# A real object starts with a quoted key or is empty, unlike {name} in prose
OBJECT_START = re.compile(r'\{\s*["}]')
FENCE_BEFORE = re.compile(r"```\w*\s*\Z")
FENCE_LOOKBACK = 40


class MissingJson(ValueError):
    """The reply has no JSON at all, for example a refusal."""


def extract_json(text: str) -> dict:
    """Get the reply object. Code blocks win over prose, then the longest object wins."""
    found: list[tuple[bool, int, dict]] = []
    start = _next_object(text, 0)
    while start is not None:
        fenced = _is_fenced(text, start)
        try:
            value, end = json.JSONDecoder().raw_decode(text, start)
        except json.JSONDecodeError as exc:
            # Do not look inside a broken object, its nested objects are not the reply
            end = -1 if fenced else text.find("```", start)
            if end < 0:
                raise _syntax_error(exc) from None
        else:
            found.append((fenced, end - start, value))
        start = _next_object(text, end)
    if not found:
        raise MissingJson("no JSON found in the pasted content")
    return max(found, key=lambda item: item[:2])[2]


def describe_error(error: ValueError) -> str:
    """Write errors as a list Gemini can read and fix."""
    if not isinstance(error, ValidationError):
        return str(error)
    items = error.errors(include_url=False, include_input=False)
    lines = [f"- {'.'.join(map(str, item['loc'])) or 'root'}: {item['msg']}" for item in items[:MAX_ERRORS]]
    if len(items) > MAX_ERRORS:
        lines.append(f"- and {len(items) - MAX_ERRORS} more errors")
    return "\n".join(lines)


def _next_object(text: str, position: int) -> int | None:
    match = OBJECT_START.search(text, position)
    return match.start() if match else None


def _is_fenced(text: str, start: int) -> bool:
    return FENCE_BEFORE.search(text[max(0, start - FENCE_LOOKBACK) : start]) is not None


def _syntax_error(exc: json.JSONDecodeError) -> ValueError:
    return ValueError(f"JSON syntax error at line {exc.lineno}, column {exc.colno}: {exc.msg}")
