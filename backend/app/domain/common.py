"""Shared types for scene JSON."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Num = Annotated[float, Field(ge=-1000, le=1000, allow_inf_nan=False)]
Pos = Annotated[float, Field(gt=0, le=1000, allow_inf_nan=False)]
Vec2 = tuple[Num, Num]
Vec3 = tuple[Num, Num, Num]
Size3 = tuple[Pos, Pos, Pos]
PartId = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]{0,39}$")]
Axis = Literal["x", "y", "z"]
Stage = Literal["blockout", "form", "detail", "material"]
STAGES: tuple[Stage, ...] = ("blockout", "form", "detail", "material")


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")
