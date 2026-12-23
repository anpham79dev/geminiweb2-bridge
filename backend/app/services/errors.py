from ..prompts import repair_prompt


class NotFound(Exception):
    pass


class Conflict(Exception):
    """The operation does not fit the current data or state."""


class InvalidReply(Exception):
    """Gemini's JSON is invalid; comes with a ready-made repair prompt."""

    def __init__(self, error: str):
        super().__init__(error)
        self.repair_prompt = repair_prompt(error)
