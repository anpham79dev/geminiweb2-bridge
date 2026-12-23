"""Gemini's reply for each prompt type."""

from typing import Literal

from pydantic import Field, model_validator

from .common import Model, PartId
from .scene import Material, Part, Scene


class Issue(Model):
    part_id: str = Field("", max_length=80)
    problem: str = Field(max_length=1000)
    fix: str = Field("", max_length=1000)


class ViewRequest(Model):
    part_id: PartId
    direction: Literal["front", "back", "left", "right", "top", "bottom", "perspective"] = "perspective"


class InitialReply(Model):
    analysis: str = Field("", max_length=8000)
    scene: Scene


class RevisionReply(Model):
    issues: list[Issue] = Field(default_factory=list, max_length=50)
    set_parts: list[Part] = Field(default_factory=list, max_length=200)
    remove_parts: list[PartId] = Field(default_factory=list, max_length=200)
    set_materials: list[Material] = Field(default_factory=list, max_length=50)
    view_requests: list[ViewRequest] = Field(default_factory=list, max_length=4)

    @model_validator(mode="after")
    def not_empty(self):
        if not (self.set_parts or self.remove_parts or self.set_materials or self.view_requests):
            raise ValueError("the revision contains no changes and no view requests")
        return self


class CriticReply(Model):
    score: int = Field(ge=0, le=100)
    verdict: Literal["pass", "revise"]
    issues: list[Issue] = Field(default_factory=list, max_length=50)
