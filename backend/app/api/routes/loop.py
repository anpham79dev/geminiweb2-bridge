from typing import Annotated

from fastapi import APIRouter, Query

from ...database import SessionLocal
from ...services.loop import submit_reply
from ...services.prompt_builder import build_prompt
from ...worker import worker
from ..deps import Db
from ..requests import MAX_NOTE, PromptKind, ReplyIn
from ..responses import project_detail

router = APIRouter(prefix="/projects/{project_id}", tags=["loop"])


@router.get("/prompt")
def read_prompt(
    project_id: int,
    s: Db,
    kind: PromptKind,
    version_id: int | None = None,
    note: Annotated[str, Query(max_length=MAX_NOTE)] = "",
):
    return build_prompt(s, project_id, kind, version_id, note)


@router.post("/replies")
def create_reply(project_id: int, body: ReplyIn):
    with SessionLocal.begin() as s:
        invalid = submit_reply(s, project_id, body.kind, body.version_id, body.text)
        result = project_detail(s, project_id)
    if invalid:
        raise invalid
    worker.notify()
    return result
