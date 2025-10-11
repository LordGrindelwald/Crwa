# lncrawl/bots/server/api/novels.py
from typing import List

from fastapi import APIRouter, Depends, Query

from ..context import ServerContext
# FIX: Import from the consolidated _base.py
from ..models._base import Novel, NovelCreate, NovelRead, NovelUpdate
from ..models.pagination import Page
from ..security import ensure_user

router = APIRouter(
    prefix="/novels",
    tags=["Novels"],
    dependencies=[Depends(ensure_user)],
)


@router.get(
    "",
    response_model=Page[NovelRead],
    summary="List all novels",
)
async def list_novels(
    context: ServerContext = Depends(),
):
    return await context.novels.get_novels()


@router.post(
    "",
    response_model=NovelRead,
    summary="Add a novel",
)
async def add_novel(
    novel: NovelCreate,
    context: ServerContext = Depends(),
):
    return await context.novels.create_novel(novel)


@router.get(
    "/{novel_id}",
    response_model=NovelRead,
    summary="Get a novel's details",
)
async def get_novel(
    novel_id: int,
    context: ServerContext = Depends(),
):
    return await context.novels.get_novel(novel_id)


@router.put(
    "/{novel_id}",
    response_model=NovelRead,
    summary="Update a novel's details",
)
async def update_novel(
    novel_id: int,
    novel: NovelUpdate,
    context: ServerContext = Depends(),
):
    return await context.novels.update_novel(novel_id, novel)


@router.delete(
    "/{novel_id}",
    summary="Delete a novel",
)
async def delete_novel(
    novel_id: int,
    context: ServerContext = Depends(),
):
    await context.novels.delete_novel(novel_id)
    return {"status": "ok"}
