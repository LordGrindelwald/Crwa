# lncrawl/bots/server/models/_base.py

from datetime import datetime
from typing import List, Optional

# Import JSON and Column for the database-specific type
from pydantic import ConfigDict # <-- Import ConfigDict
from sqlalchemy import JSON, Column
from sqlmodel import Field, Relationship, SQLModel

from .enums import JobStatus, NovelStatus, RunState, UserRole


class AppBaseModel(SQLModel):
    pass


# Originally from user.py
class UserBase(AppBaseModel):
    email: str = Field(unique=True, index=True)
    full_name: Optional[str] = None
    role: UserRole = Field(default=UserRole.user)
    is_active: bool = Field(default=True)


class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str = Field(...)
    novels: List["Novel"] = Relationship(back_populates="owner")


class UserCreate(UserBase):
    password: str


class UserRead(UserBase):
    id: int


class UserUpdate(SQLModel):
    full_name: Optional[str] = None
    password: Optional[str] = None


# New model for security.py
class LoginRequest(SQLModel):
    username: str
    password: str


# Originally from novel.py
class NovelBase(AppBaseModel):
    title: str = Field(index=True)
    author: Optional[str] = Field(default=None, index=True)
    cover: Optional[str] = None
    lang: str = Field(index=True)
    summary: Optional[str] = None
    status: NovelStatus = NovelStatus.UNKNOWN
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    meta: Optional[dict] = Field(default=None, sa_column=Column(JSON))


class Novel(NovelBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    owner_id: Optional[int] = Field(default=None, foreign_key="user.id")
    owner: Optional["User"] = Relationship(back_populates="novels")
    jobs: List["Job"] = Relationship(back_populates="jobs")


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


# Originally from job.py
class Artifact(AppBaseModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(...)
    path: str = Field(...)
    size: float = Field(...)
    job_id: int = Field(foreign_key="job.id")
    job: "Job" = Relationship(back_populates="artifacts")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Job(AppBaseModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    novel_id: int = Field(foreign_key="novel.id")
    novel: "Novel" = Relationship(back_populates="jobs")
    status: JobStatus = Field(default=JobStatus.pending)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    artifacts: List["Artifact"] = Relationship(back_populates="job")


class JobDetail(Job):
    # This is the fix for the Pydantic schema error
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    state: Optional[RunState] = None


class JobRequest(SQLModel):
    query: str
    force: bool = False
    pack_by_volume: bool = False
    output_formats: List[str] = Field(default_factory=list)
    chapter_rules: Optional[dict] = Field(default=None)
    login: Optional[dict] = Field(default=None)

