from ..prompts import missing_json_prompt, repair_prompt
from .reply_json import MissingJson, describe_error


class NotFound(Exception):
    pass


class Conflict(Exception):
    """The operation does not fit the current data or state."""


class InvalidReply(Exception):
    """Gemini's reply is unusable; comes with a ready-made prompt that matches the cause."""

    def __init__(self, cause: ValueError):
        super().__init__(describe_error(cause))
        self.cause = cause
        self.repair_prompt = missing_json_prompt() if isinstance(cause, MissingJson) else repair_prompt(str(self))
