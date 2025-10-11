# lncrawl/bots/server/services/jobs.py
from typing import TYPE_CHECKING, Optional

from sqlmodel import select

from ..exceptions import NotFoundError
# FIX: Import from the consolidated _base.py
from ..models._base import Job, JobRequest, Novel
from ..models.enums import JobStatus
from ..models.pagination import Page

if TYPE_CHECKING:
    from ..context import ServerContext


class JobService:
    def __init__(self, context: "ServerContext"):
        self.context = context

    async def get_all_jobs(self) -> Page[Job]:
        query = select(Job).order_by(Job.created_at.desc())
        return await self.context.db.paginate(query)

    async def get_jobs_for_novel(self, novel_id: int) -> Page[Job]:
        query = select(Job).where(Job.novel_id == novel_id).order_by(Job.created_at.desc())
        return await self.context.db.paginate(query)

    async def get_job(self, job_id: int) -> Optional[Job]:
        query = select(Job).where(Job.id == job_id)
        result = await self.context.db.exec(query)
        job = result.first()
        if not job:
            raise NotFoundError("Job not found")
        return job

    async def create_job(self, job_request: JobRequest) -> Job:
        novel = await self.context.novels.create_novel(job_request.query)
        db_job = Job(novel_id=novel.id)
        self.context.db.add(db_job)
        await self.context.db.commit()
        await self.context.db.refresh(db_job)
        return db_job

    async def cancel_job(self, job_id: int) -> Job:
        job = await self.get_job(job_id)
        if job.status in [JobStatus.completed, JobStatus.failed, JobStatus.cancelled]:
            return job

        job.status = JobStatus.cancelled
        self.context.db.add(job)
        await self.context.db.commit()
        await self.context.db.refresh(job)
        return job
