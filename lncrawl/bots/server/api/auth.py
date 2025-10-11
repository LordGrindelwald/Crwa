# lncrawl/bots/server/api/auth.py
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from ..context import ServerContext
# FIX: Import from the consolidated _base.py
from ..models._base import (User, UserCreate, UserRead)
from ..security import create_access_token
from ..services.users import (CreateRequest, ForgotPasswordRequest,
                              ResetPasswordRequest)

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)


@router.post("/token", summary="Get access token")
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    context: ServerContext = Depends(),
):
    user = await context.users.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(
        minutes=context.config.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/create", response_model=UserRead, summary="Create new user")
async def create_user(
    data: CreateRequest,
    context: ServerContext = Depends(),
):
    return await context.users.create_user(data)


@router.post("/forgot-password", summary="Request password reset")
async def forgot_password(
    data: ForgotPasswordRequest,
    context: ServerContext = Depends(),
):
    await context.users.request_password_reset(data.email)
    return {"message": "Password reset email sent"}


@router.post("/reset-password", summary="Reset password")
async def reset_password(
    data: ResetPasswordRequest,
    context: ServerContext = Depends(),
):
    await context.users.reset_password(data)
    return {"message": "Password reset successful"}
