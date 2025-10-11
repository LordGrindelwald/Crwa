# lncrawl/bots/server/api/users.py
from typing import List

from fastapi import APIRouter, Depends

from ..context import ServerContext
# FIX: Import from the consolidated _base.py
from ..models._base import User, UserRead, UserUpdate
from ..models.pagination import Page
from ..security import ensure_admin, get_current_active_user

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.get(
    "/me",
    response_model=UserRead,
    summary="Get current user info",
    dependencies=[Depends(get_current_active_user)],
)
async def read_users_me(
    context: ServerContext = Depends(),
    current_user: User = Depends(get_current_active_user),
):
    return current_user


@router.post(
    "/me",
    response_model=UserRead,
    summary="Update current user info",
    dependencies=[Depends(get_current_active_user)],
)
async def update_users_me(
    data: UserUpdate,
    context: ServerContext = Depends(),
    current_user: User = Depends(get_current_active_user),
):
    return await context.users.update_user(current_user.id, data)


@router.get(
    "",
    response_model=Page[UserRead],
    summary="List all users",
    dependencies=[Depends(ensure_admin)],
)
async def list_all_users(
    context: ServerContext = Depends(),
):
    return await context.users.get_all_users()
