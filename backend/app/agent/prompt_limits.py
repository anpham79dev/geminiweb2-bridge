"""Shorten prompts to what Gemini web accepts, least useful parts first."""

from collections.abc import Callable
from dataclasses import dataclass, replace

MAX_PROMPT = 100_000
HISTORY_RESULT = 1500
NOTE = "… (shortened to fit, ask again for the part you need)"


class PromptTooLong(Exception):
    pass


@dataclass(frozen=True)
class Cut:
    """How much of each kind of text to keep. None means all."""

    history: bool = True
    reads: int | None = None
    commands: int | None = None

    def read(self, text: str) -> str:
        return text if self.reads is None or len(text) <= self.reads else f"{text[: self.reads]}\n{NOTE}"

    def command(self, text: str) -> str:
        """The end of a command's output says how it went."""
        return text if self.commands is None or len(text) <= self.commands else f"{NOTE}\n{text[-self.commands :]}"

    def for_history(self) -> "Cut":
        return replace(self, reads=HISTORY_RESULT, commands=HISTORY_RESULT)


# Older turns go first, then file contents, then command output
LEVELS = (
    Cut(),
    Cut(history=False),
    *(Cut(history=False, reads=size) for size in (20_000, 10_000, 5_000, 2_000)),
    *(Cut(history=False, reads=2_000, commands=size) for size in (8_000, 2_000, 500)),
)


def fit(build: Callable[[Cut], str], limit: int = MAX_PROMPT) -> str:
    for cut in LEVELS:
        if len(text := build(cut)) <= limit:
            return text
    raise PromptTooLong(f"the prompt is longer than {limit} characters even after shortening")
