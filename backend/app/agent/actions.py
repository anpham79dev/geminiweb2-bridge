"""Actions and replies that Gemini is allowed to return."""

from typing import Annotated, Literal, Union

from pydantic import Field, model_validator

from ..domain.common import Model

FilePath = Annotated[str, Field(min_length=1, max_length=500)]
FILE_CHANGES = ("edit_file", "create_file", "delete_file")
READ_ONLY = ("list_files", "read_file", "search")


class ListFiles(Model):
    type: Literal["list_files"]
    path: str = Field(".", max_length=500)


class ReadFile(Model):
    type: Literal["read_file"]
    path: FilePath
    start_line: int = Field(1, ge=1)
    end_line: int | None = Field(None, ge=1)


class Search(Model):
    type: Literal["search"]
    text: str = Field(min_length=1, max_length=300)
    glob: str = Field("*", max_length=200)


class Edit(Model):
    old_text: str = Field(min_length=1)
    new_text: str


class EditFile(Model):
    type: Literal["edit_file"]
    path: FilePath
    edits: list[Edit] = Field(min_length=1, max_length=50)


class CreateFile(Model):
    type: Literal["create_file"]
    path: FilePath
    content: str


class DeleteFile(Model):
    type: Literal["delete_file"]
    path: FilePath


class RunCommand(Model):
    type: Literal["run_command"]
    command: str = Field(min_length=1, max_length=4000)
    reason: str = Field("", max_length=500)


Action = Annotated[
    Union[ListFiles, ReadFile, Search, EditFile, CreateFile, DeleteFile, RunCommand],
    Field(discriminator="type"),
]


class AgentReply(Model):
    message: str = Field(min_length=1, max_length=50_000)
    plan: list[Annotated[str, Field(max_length=500)]] = Field(default_factory=list, max_length=30)
    actions: list[Action] = Field(default_factory=list, max_length=30)
    status: Literal["continue", "question", "done"]

    @model_validator(mode="after")
    def check_actions(self):
        if self.status == "continue" and not self.actions:
            raise ValueError("status continue requires at least one action")
        paths = [a.path.replace("\\", "/").lower() for a in self.actions if a.type in FILE_CHANGES]
        if repeated := sorted({p for p in paths if paths.count(p) > 1}):
            raise ValueError(f"each file may have only one changing action per turn: {', '.join(repeated)}")
        return self


def require_allowed(reply: AgentReply, mode: str) -> None:
    if mode == "ask" and any(action.type not in READ_ONLY for action in reply.actions):
        raise ValueError("in Ask mode, only list_files, read_file and search are allowed")
