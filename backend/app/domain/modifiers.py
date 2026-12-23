"""Modifiers Gemini may use."""

from typing import Annotated, Literal, Union

from pydantic import Field

from .common import Axis, Model, PartId, Pos, Vec3


class Bevel(Model):
    type: Literal["bevel"]
    width: Pos
    segments: int = Field(3, ge=1, le=8)


class Subdivision(Model):
    type: Literal["subdivision"]
    levels: int = Field(2, ge=1, le=3)


class Solidify(Model):
    type: Literal["solidify"]
    thickness: Pos


class Mirror(Model):
    """Mirror across the origin of the whole model, not of the part."""

    type: Literal["mirror"]
    axes: list[Axis] = Field(min_length=1, max_length=3)


class Array(Model):
    type: Literal["array"]
    count: int = Field(ge=2, le=100)
    offset: Vec3


class Boolean(Model):
    type: Literal["boolean"]
    operation: Literal["difference", "union", "intersect"] = "difference"
    target: PartId


Modifier = Annotated[
    Union[Bevel, Subdivision, Solidify, Mirror, Array, Boolean],
    Field(discriminator="type"),
]
