"""First-turn prompt: from the request and concept to scene JSON."""

from .scene_format import FORMAT
from .shared import ONLY_JSON, STAGE_GOALS


def initial_prompt(prompt: str, stage: str, has_concept: bool, note: str) -> str:
    source = "the attached concept image and the request" if has_concept else "the request"
    return f"""\
You are a 3D modeling artist. From {source} below, describe the model as scene JSON for Blender to build.

# Request
{prompt}
{f"Additional note: {note}" if note else ""}

# Current stage
{STAGE_GOALS[stage]}

# How to work
1. Analyze the overall shape, list the parts and estimate real-world dimensions.
2. Choose the most suitable shape for each part. Avoid assembling blocks when the object has curves.
3. Calculate positions so that parts touch or slightly penetrate each other, with nothing floating.

# Format
{FORMAT}
## Spec (checklist, declared only in this turn and never changed later)
{{"dimensions":[X,Y,Z], "dimension_tolerance"=0.1, "symmetric_axis"=null or "x" or "y", "max_triangles"=200000, "required_parts"=[id...], "open_parts"=[ids with an intentionally open mesh], "detached_parts"=[ids intentionally not touching]}}

# Return
{ONLY_JSON}
{{"analysis":"short analysis","scene":{{"name":"...","spec":{{...}},"materials":[...],"parts":[...]}}}}
"""
