"""Shapes Gemini may use."""

from typing import Annotated, Literal, Union

from pydantic import Field, model_validator

from .common import Axis, Model, Num, Pos, Size3, Vec2, Vec3


class Box(Model):
    type: Literal["box"]
    size: Size3


class Cylinder(Model):
    type: Literal["cylinder"]
    radius: Pos
    radius_top: Annotated[float, Field(ge=0, le=1000)] | None = None
    height: Pos
    segments: int = Field(48, ge=3, le=128)


class Sphere(Model):
    type: Literal["sphere"]
    radius: Pos
    segments: int = Field(48, ge=8, le=128)


class Torus(Model):
    type: Literal["torus"]
    radius: Pos
    tube_radius: Pos
    segments: int = Field(64, ge=8, le=160)
    tube_segments: int = Field(20, ge=4, le=64)


class Lathe(Model):
    """Revolve the profile [radius, z] around the Z axis."""

    type: Literal["lathe"]
    profile: list[tuple[Annotated[float, Field(ge=0, le=1000)], Num]] = Field(min_length=2, max_length=100)
    smooth: bool = True
    segments: int = Field(64, ge=6, le=160)


class LoftSection(Model):
    center: Vec3
    size: tuple[Pos, Pos]
    # 2 = ellipse, 4 = rounded square, 8 and up = nearly rectangular
    roundness: float = Field(2.0, ge=1.0, le=20.0)
    twist: Num = 0.0


class Loft(Model):
    """Smoothly connect multiple cross-sections perpendicular to `axis`."""

    type: Literal["loft"]
    axis: Axis = "z"
    sections: list[LoftSection] = Field(min_length=2, max_length=60)
    smooth: bool = True
    segments: int = Field(40, ge=8, le=128)


class CircleProfile(Model):
    type: Literal["circle"]
    radius: Pos


class RectProfile(Model):
    type: Literal["rect"]
    size: tuple[Pos, Pos]
    roundness: float = Field(6.0, ge=1.0, le=20.0)


class PolygonProfile(Model):
    type: Literal["polygon"]
    points: list[Vec2] = Field(min_length=3, max_length=100)


class SweepPoint(Model):
    position: Vec3
    scale: Pos = 1.0


class Sweep(Model):
    """Sweep a profile along a curve through the points."""

    type: Literal["sweep"]
    profile: Annotated[Union[CircleProfile, RectProfile, PolygonProfile], Field(discriminator="type")]
    path: list[SweepPoint] = Field(min_length=2, max_length=100)
    closed: bool = False
    smooth: bool = True
    segments: int = Field(24, ge=6, le=96)

    @model_validator(mode="after")
    def check_path(self):
        if self.closed and len(self.path) < 3:
            raise ValueError("a closed sweep needs at least 3 points")
        pts = [p.position for p in self.path]
        pairs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if self.closed else [])
        if any(sum((a - b) ** 2 for a, b in zip(p, q)) < 1e-12 for p, q in pairs):
            raise ValueError("sweep has two identical consecutive points")
        return self


class Extrude(Model):
    """Extrude a 2D polygon (XY plane) along the Z axis, centered on its thickness."""

    type: Literal["extrude"]
    points: list[Vec2] = Field(min_length=3, max_length=200)
    depth: Pos
    smooth: bool = False


class Mesh(Model):
    """Free-form coarse mesh, usually paired with the subdivision modifier."""

    type: Literal["mesh"]
    vertices: list[Vec3] = Field(min_length=4, max_length=2000)
    faces: list[Annotated[list[int], Field(min_length=3, max_length=32)]] = Field(min_length=1, max_length=2000)

    @model_validator(mode="after")
    def check_faces(self):
        n = len(self.vertices)
        for i, face in enumerate(self.faces):
            if any(v < 0 or v >= n for v in face):
                raise ValueError(f"faces[{i}] points to a missing vertex ({n} vertices, counted from 0)")
            if len(set(face)) != len(face):
                raise ValueError(f"faces[{i}] repeats a vertex")
        return self


Shape = Annotated[
    Union[Box, Cylinder, Sphere, Torus, Lathe, Loft, Sweep, Extrude, Mesh],
    Field(discriminator="type"),
]
PRIMITIVES = {"box", "cylinder", "sphere", "torus"}
