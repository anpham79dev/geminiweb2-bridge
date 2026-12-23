"""Choose the prompt and attached images for each turn type."""

from sqlalchemy.orm import Session

from .. import prompts
from ..database import AssetVersion, Project
from ..storage import CONCEPT_FILE
from .queries import find_approved_concept, find_critic_issues, get_editable_model, get_project, get_ready_model


def build_prompt(s: Session, project_id: int, kind: str, version_id: int | None, note: str) -> dict:
    project = get_project(s, project_id)
    if kind == "concept":
        return {"text": prompts.concept_prompt(project.prompt), "attachments": []}
    concept = find_approved_concept(s, project_id)
    if kind == "initial":
        text = prompts.initial_prompt(project.prompt, project.stage, concept is not None, note)
        return {"text": text, "attachments": _attachments(concept)}
    if kind == "critic":
        version = get_ready_model(s, project_id, version_id)
        text = prompts.critic_prompt(project.prompt, version.stage, concept is not None)
    else:
        version = get_editable_model(s, project_id, version_id)
        text = _revision_text(s, project, version, concept is not None, note)
    return {"text": text, "attachments": _attachments(concept, version)}


def _revision_text(s: Session, project: Project, version: AssetVersion, has_concept: bool, note: str) -> str:
    context = prompts.RevisionContext(
        prompt=project.prompt,
        stage=project.stage,
        scene=version.scene,
        report=version.report,
        locked_parts=project.locked_parts,
        critic_issues=find_critic_issues(s, version.id),
        note=note,
        has_concept=has_concept,
    )
    return prompts.revision_prompt(context)


def _attachments(concept: AssetVersion | None, version: AssetVersion | None = None) -> list[dict]:
    files = [(concept, CONCEPT_FILE)] if concept else []
    if version:
        files += [(version, name) for name in version.report["sheets"]]
    return [{"version_id": owner.id, "file": name} for owner, name in files]
