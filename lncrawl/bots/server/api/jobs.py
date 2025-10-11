# lncrawl/bots/server/api/jobs.py
from typing import List

from fastapi import APIRouter, Depends, Query

from ..context import ServerContext
# FIX: Import from the consolidated _base.py
from ..models._base import Job, JobDetail, JobRequest, NovelRead
from ..models.pagination import Page
from ..security import ensure_user

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
    dependencies=[Depends(ensure_user)],
)


@router.get(
    "",
    response_model=Page[Job],
    summary="List jobs",
)
async def list_jobs(
    novel_id: int = Query(None, description="Filter by novel id"),
    context: ServerContext = Depends(),
):
    if novel_id:
        return await context.jobs.get_jobs_for_novel(novel_id)
    return await context.jobs.get_all_jobs()


@router.post(
    "",
    response_model=Job,
    summary="Create a new job",
)
async def create_job(
    job: JobRequest,
    context: ServerContext = Depends(),
):
    return await context.jobs.create_job(job)


@router.get(
    "/{job_id}",
    response_model=JobDetail,
    summary="Get job details",
)
async def get_job(
    job_id: int,
    context: ServerContext = Depends(),
):
    return await context.jobs.get_job(job_id)


@router.delete(
    "/{job_id}",
    summary="Cancel a job",
)
async def cancel_job(
    job_id: int,
    context: ServerContext = Depends(),
):
    await context.jobs.cancel_job(job_id)
    return {"status": "ok"}
