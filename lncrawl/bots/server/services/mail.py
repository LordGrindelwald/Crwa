# lncrawl/bots/server/services/mail.py
import logging
from pathlib import Path
from typing import TYPE_CHECKING, Dict, List

from fastapi_mail import ConnectionConfig, FastMail, MessageSchema

# FIX: Import from the consolidated _base.py
from ..models._base import JobDetail, User, RunState

if TYPE_CHECKING:
    from ..context import ServerContext


logger = logging.getLogger(__name__)


class MailService:
    def __init__(self, context: "ServerContext"):
        self.context = context

    def prepare(self):
        conf = ConnectionConfig(
            MAIL_USERNAME=self.context.config.MAIL_USERNAME,
            MAIL_PASSWORD=self.context.config.MAIL_PASSWORD,
            MAIL_FROM=self.context.config.MAIL_FROM,
            MAIL_PORT=self.context.config.MAIL_PORT,
            MAIL_SERVER=self.context.config.MAIL_SERVER,
            MAIL_TLS=self.context.config.MAIL_TLS,
            MAIL_SSL=self.context.config.MAIL_SSL,
            USE_CREDENTIALS=self.context.config.MAIL_USE_CREDENTIALS,
            VALIDATE_CERTS=self.context.config.MAIL_VALIDATE_CERTS,
            TEMPLATE_FOLDER=Path(__file__).parent.parent / "emails",
        )
        self.fm = FastMail(conf)

    async def send_job_status_update(self, job: JobDetail):
        if not job.novel.owner or not job.novel.owner.email:
            return

        if job.state:
            job.state.progress = round(job.state.progress, 2)

        template_body = {
            "job": job.dict(),
            "novel": job.novel.dict(),
            "owner": job.novel.owner.dict(),
            "link": f"{self.context.config.server_url}/#/jobs/{job.id}",
        }
        await self.send_email(
            recipients=[job.novel.owner.email],
            subject=f"Job {job.id} for '{job.novel.title}' is {job.status.value}",
            template_name="job.jinja2",
            template_body=template_body,
        )

    async def send_new_account_email(self, user: User, otp: str):
        template_body = {
            "otp": otp,
            "user": user.dict(),
            "link": f"{self.context.config.server_url}/#/login?email={user.email}",
        }
        await self.send_email(
            recipients=[user.email],
            subject="New account verification",
            template_name="otp.jinja2",
            template_body=template_body,
        )

    async def send_password_reset_email(self, user: User, otp: str):
        template_body = {
            "otp": otp,
            "user": user.dict(),
            "link": f"{self.context.config.server_url}/#/reset-password?email={user.email}",
        }
        await self.send_email(
            recipients=[user.email],
            subject="Password reset request",
            template_name="repass.jinja2",
            template_body=template_body,
        )

    async def send_email(
        self,
        recipients: List[str],
        subject: str,
        template_name: str,
        template_body: Dict,
    ):
        if not self.context.config.MAIL_ENABLED:
            return

        message = MessageSchema(
            subject=subject,
            recipients=recipients,
            template_body=template_body,
        )
        await self.fm.send_message(message, template_name=template_name)

    def close(self):
        pass
