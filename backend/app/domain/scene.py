"""The complete scene: checklist, materials and parts."""

from collections import Counter
from collections.abc import Iterator
from typing import Literal

from pydantic import Field, model_validator

from .common import Model, PartId, Size3, Vec3
from .modifiers import Boolean, Modifier
from .shapes import Shape


class Material(Model):
    id: PartId
    color: str = Field(pattern=r"^#[0-9a-fA-F]{6}$")
    roughness: float = Field(0.5, ge=0, le=1)
    metallic: float = Field(0.0, ge=0, le=1)
    transmission: float = Field(0.0, ge=0, le=1)
    emission: float = Field(0.0, ge=0, le=50)


class Part(Model):
    id: PartId
    label: str = Field("", max_length=80)
    shape: Shape
    location: Vec3 = (0, 0, 0)
    rotation: Vec3 = (0, 0, 0)
    material: PartId | None = None
    modifiers: list[Modifier] = Field(default_factory=list, max_length=10)
    # Part used only for boolean cuts, not exported to GLB
    cutter: bool = False
    # Why a primitive is kept from the form stage onward
    primitive_reason: str = Field("", max_length=300)


class Spec(Model):
    """Checklist for the object. Fixed in the first turn; revision turns cannot change it."""

    dimensions: Size3
    dimension_tolerance: float = Field(0.1, gt=0, le=1)
    symmetric_axis: Literal["x", "y"] | None = None
    max_triangles: int = Field(200_000, ge=100, le=2_000_000)
    required_parts: list[PartId] = Field(default_factory=list, max_length=100)
    open_parts: list[PartId] = Field(default_factory=list, max_length=100)
    detached_parts: list[PartId] = Field(default_factory=list, max_length=100)


class Scene(Model):
    name: str = Field(min_length=1, max_length=120)
    spec: Spec
    materials: list[Material] = Field(default_factory=list, max_length=50)
    parts: list[Part] = Field(min_length=1, max_length=200)

    @model_validator(mode="after")
    def check_references(self):
        errors = [
            *_duplicates("part", [p.id for p in self.parts]),
            *_duplicates("material", [m.id for m in self.materials]),
            *self._material_errors(),
            *self._boolean_errors(),
        ]
        if all(part.cutter for part in self.parts):
            errors.append("the scene has only cutters, no part to export")
        if errors:
            raise ValueError("; ".join(errors))
        return self

    def _material_errors(self) -> Iterator[str]:
        known = {m.id for m in self.materials}
        for part in self.parts:
            if part.material and part.material not in known:
                yield f"part '{part.id}' uses a material that does not exist '{part.material}'"

    def _boolean_errors(self) -> Iterator[str]:
        parts = {p.id: p for p in self.parts}
        for part in self.parts:
            for modifier in part.modifiers:
                if isinstance(modifier, Boolean):
                    yield from _check_boolean(part, modifier, parts)


def _duplicates(label: str, ids: list[str]) -> Iterator[str]:
    for value, count in Counter(ids).items():
        if count > 1:
            yield f"duplicate {label} id '{value}'"


def _check_boolean(part: Part, modifier: Boolean, parts: dict[str, Part]) -> Iterator[str]:
    target = parts.get(modifier.target)
    if target is None:
        yield f"part '{part.id}' has a boolean with a part that does not exist '{modifier.target}'"
    elif not target.cutter:
        yield f"part '{modifier.target}' must have cutter=true for '{part.id}' to use it in a boolean"
    if part.cutter:
        yield f"cutter '{part.id}' must not have a boolean modifier"
