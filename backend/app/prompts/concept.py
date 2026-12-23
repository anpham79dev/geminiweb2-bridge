"""Prompt for generating the concept image."""


def concept_prompt(prompt: str) -> str:
    return f"""\
Create a concept image to build a 3D model from.

Request: {prompt}

- A single object, fully visible, 3/4 view from the front, slightly from above.
- Plain light gray background, soft studio lighting, no text, no people, no other objects.
- Clear shapes and joints that could be built in reality. Avoid tiny patterns and ambiguous details.
"""
