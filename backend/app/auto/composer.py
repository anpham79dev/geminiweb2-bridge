"""How much text the Gemini input box accepts. It cuts longer text silently, so the extension measures it."""

from ..agent.prompt_limits import MAX_PROMPT

# Leaves room for text that grows a little when secrets are replaced
MARGIN = 0.95


class Composer:
    def __init__(self) -> None:
        self.limit = MAX_PROMPT

    def lower_limit(self, measured: int) -> bool:
        """False if prompts already respect this limit, so trying again would not help."""
        limit = int(measured * MARGIN)
        if limit >= self.limit:
            return False
        self.limit = limit
        return True


composer = Composer()
