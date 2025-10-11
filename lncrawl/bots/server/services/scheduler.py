# lncrawl/bots/server/services/scheduler.py
from typing import TYPE_CHECKING

from apscheduler.schedulers.asyncio import AsyncIOScheduler

# FIX: Import from the consolidated _base.py
from ..models._base import Job

if TYPE_CHECKING:
    from ..context import ServerContext


class JobScheduler:
    def __init__(self, context: "ServerContext"):
        self.context = context
        self.scheduler = AsyncIOScheduler(
            {
                "apscheduler.jobstores.default": {
                    "type": "sqlalchemy",
                    "url": self.context.config.DATABASE_URL,
                },
                "apscheduler.executors.default": {
                    "class": "apscheduler.executors.pool:ThreadPoolExecutor",
                    "max_workers": "20",
                },
                "apscheduler.job_defaults.coalesce": "false",
                "apscheduler.job_defaults.max_instances": "3",
            }
        )

    def start(self):
        self.scheduler.start()

    def schedule_job(self, job: Job):
        self.scheduler.add_job(
            self.context.runner.run_job,
            "date",
            run_date=None,
            args=[job.id],
            id=str(job.id),
            name=f"Job {job.id} for novel {job.novel_id}",
            misfire_grace_time=3600,
            replace_existing=True,
        )

    def close(self):
        self.scheduler.shutdown()

