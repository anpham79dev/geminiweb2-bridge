"""Render multiple views: a material version and a version colored by part."""

import os

import bpy

from .camera import create_camera, frame
from .engines import use_id_engine, use_material_engine
from .labels import project_labels
from .lighting import setup_lighting
from .output import setup_output
from .shots import plan_shots


def render_views(objects, out_dir, view_requests):
    setup_output()
    setup_lighting()
    camera = create_camera()
    shots = plan_shots(objects, view_requests)
    use_material_engine()
    images = [_render_shot(camera, shot, "material", out_dir) for shot in shots]
    use_id_engine(objects)
    for shot in shots:
        image = _render_shot(camera, shot, "ids", out_dir)
        images.append({**image, "labels": project_labels(camera, objects)})
    return images


def _render_shot(camera, shot, mode, out_dir):
    frame(camera, shot.targets, shot.view, shot.margin)
    filename = f"{mode}_{shot.name}.png"
    bpy.context.scene.render.filepath = os.path.join(out_dir, filename)
    bpy.ops.render.render(write_still=True)
    return {"file": filename, "mode": mode, "view": shot.view, "part_id": shot.part_id, "labels": []}
