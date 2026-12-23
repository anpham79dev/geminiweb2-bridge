"""Steps for processing a job, from input data to the result set."""

import os

from .building import build_scene, export_glb, import_glb
from .checks import run_checks
from .measure import measure
from .rendering import render_views


def run_job(job, out_dir):
    objects, metrics, findings = HANDLERS[job["kind"]](job)
    export_glb(objects, os.path.join(out_dir, "model.glb"))
    images = render_views(objects, out_dir, job.get("view_requests", []))
    return {"ok": True, "metrics": metrics, "findings": findings, "images": images}


def _run_scene(job):
    objects = build_scene(job["scene"])
    metrics = measure(objects)
    return objects, metrics, run_checks(objects, job["scene"]["spec"], metrics)


def _run_glb(job):
    objects = import_glb(job["source"], job["target_height"], job["max_triangles"])
    return objects, measure(objects), []


HANDLERS = {"scene": _run_scene, "glb": _run_glb}
