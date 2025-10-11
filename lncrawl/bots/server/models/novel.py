from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlmodel import Field, Relationship, SQLModel

from ._base import AppBaseModel
from .enums import NovelStatus
from .job import Job

if TYPE_CHECKING:
    from .user import User


class NovelBase(AppBaseModel):
    # The line below is the only change.
    # The `description` attribute has been removed.
    title: str = Field(index=True)
    
    author: Optional[str] = Field(default=None, index=True)
    cover: Optional[str] = None
    lang: str = Field(index=True)
    summary: Optional[str] = None
    status: NovelStatus = NovelStatus.UNKNOWN
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    meta: Optional[dict] = Field(default=None)


class Novel(NovelBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    owner_id: Optional[int] = Field(default=None, foreign_key="user.id")
    owner: Optional["User"] = Relationship(back_populates="novels")

    jobs: List["Job"] = Relationship(back_populates="novel")


class NovelCreate(NovelBase):
    pass


class NovelRead(NovelBase):
    id: int
    owner_id: Optional[int] = None


class NovelUpdate(SQLModel):
    title: Optional[str] = None
    author: Optional[str] = None
    cover: Optional[str] = None
    summary: Optional[str] = None
    status: Optional[NovelStatus] = None

