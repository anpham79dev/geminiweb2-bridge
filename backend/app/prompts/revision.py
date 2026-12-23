"""Revision-turn prompt: resend the scene, measurements and errors so Gemini can keep fixing."""

from dataclasses import dataclass

from .scene_format import FORMAT
from .shared import ONLY_JSON, STAGE_GOALS, dump_json

EMPTY_VALUES = ("", None, [], False)

INSTRUCTIONS = """\
1. Look closely at every rendered view and compare it with the {reference}. List flaws by id in issues before fixing.
2. Fix all major flaws in one turn. Keep what is already good.
3. If a part has the wrong shape, replace its shape entirely instead of just moving it.
4. set_parts must contain complete parts, because each replaces the entire old part with the same id. New ids are added.
5. If you need a closer look, use view_requests (at most 4); the images will be available next turn."""

REPLY_SHAPE = (
    '{"issues":[{"part_id":"...","problem":"...","fix":"..."}],"set_parts":[...],"remove_parts":[],'
    '"set_materials":[],"view_requests":[{"part_id":"...","direction":"front|back|left|right|top|bottom|perspective"}]}'
)


@dataclass
class RevisionContext:
    prompt: str
    stage: str
    scene: dict
    report: dict
    locked_parts: list[str]
    critic_issues: list[dict]
    note: str
    has_concept: bool


def revision_prompt(ctx: RevisionContext) -> str:
    sections = [
        _introduction(ctx),
        _section("Original request", ctx.prompt),
        _section("Current stage", STAGE_GOALS[ctx.stage]),
        _section("Measurements from Blender", _metrics(ctx.report["metrics"])),
        _section("Errors detected by code", _findings(ctx.report["findings"])),
        _section("Critic's comments", _critique(ctx.critic_issues)),
        _section("Project owner's feedback (highest priority)", ctx.note),
        _section("Current scene", dump_json(_compact(ctx.scene))),
        _section("Locked parts, must not be edited", ", ".join(ctx.locked_parts)),
        _section("How to work", INSTRUCTIONS.format(reference="concept" if ctx.has_concept else "request")),
        _section("Format", FORMAT),
        _section("Return", f"{ONLY_JSON}\n{REPLY_SHAPE}"),
    ]
    return "\n\n".join(section for section in sections if section)


def _section(title: str, body: str) -> str:
    """Drop empty sections entirely instead of leaving a bare heading."""
    body = body.strip()
    return f"# {title}\n{body}" if body else ""


def _introduction(ctx: RevisionContext) -> str:
    images = ["material render", "color-coded image labeled with each part's id"]
    if ctx.has_concept:
        images.insert(0, "concept image")
    if "closeups.png" in ctx.report["sheets"]:
        images.append("close-ups")
    return f"You are a 3D modeling artist revising a model. Attached images: {', '.join(images)}."


def _metrics(metrics: dict) -> str:
    boxes = {part["id"]: {"min": part["min"], "max": part["max"]} for part in metrics["parts"]}
    return (
        f"Overall size: {metrics['size']} m, {metrics['triangles']} triangles.\n"
        f"Bounding box of each part: {dump_json(boxes)}"
    )


def _findings(findings: list[dict]) -> str:
    return "\n".join(f"- [{f['level']}] {f['message']}" for f in findings) or "- No errors."


def _critique(issues: list[dict]) -> str:
    return "\n".join(f"- {i['part_id'] or 'overall'}: {i['problem']} {i['fix']}".rstrip() for i in issues)


def _compact(scene: dict) -> dict:
    """Drop empty fields to shorten the prompt."""
    parts = [{k: v for k, v in part.items() if v not in EMPTY_VALUES} for part in scene["parts"]]
    return {**scene, "parts": parts}
