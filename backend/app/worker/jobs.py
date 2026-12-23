"""Read and write job status in MySQL."""

from dataclasses import dataclass

from sqlalchemy import select

from ..database import AssetVersion, Job, Project, SessionLocal
from .errors import JobError
from .scoring import score_findings

MAX_ATTEMPTS = 2


@dataclass
class ClaimedJob:
    id: int
    payload: dict
    attempts: int
    version: AssetVersion


@dataclass
class BuildOutput:
    report: dict
    sha256: str


def requeue_interrupted() -> None:
    """Put jobs left unfinished by the previous run back in the queue."""
    with SessionLocal.begin() as session:
        for job in session.scalars(select(Job).where(Job.status == "running")):
            job.status = "queued"


def claim_next() -> ClaimedJob | None:
    with SessionLocal.begin() as session:
        query = select(Job).where(Job.status == "queued").order_by(Job.id).limit(1).with_for_update()
        job = session.scalar(query)
        if job is None:
            return None
        job.status = "running"
        job.attempts += 1
        version = session.get_one(AssetVersion, job.version_id)
        return ClaimedJob(job.id, job.payload, job.attempts, version)


def complete(claimed: ClaimedJob, output: BuildOutput) -> None:
    with SessionLocal.begin() as session:
        job, version, project = _load(session, claimed)
        job.status, job.error = "done", None
        version.status = "ready"
        version.report, version.sha256 = output.report, output.sha256
        version.score = score_findings(output.report["findings"])
        _leave_processing(project, "waiting_model_approval")


def fail(claimed: ClaimedJob, error: Exception) -> None:
    retry = isinstance(error, JobError) and error.retry and claimed.attempts < MAX_ATTEMPTS
    with SessionLocal.begin() as session:
        job, version, project = _load(session, claimed)
        job.error = str(error)
        if retry:
            job.status = "queued"
            return
        job.status = version.status = "failed"
        version.error = str(error)
        _leave_processing(project, "waiting_manual_input")


def _load(session, claimed: ClaimedJob) -> tuple[Job, AssetVersion, Project]:
    job = session.get_one(Job, claimed.id)
    version = session.get_one(AssetVersion, job.version_id)
    return job, version, session.get_one(Project, version.project_id)


def _leave_processing(project: Project, status: str) -> None:
    if project.status == "model_processing":
        project.status = status
