from datetime import timedelta
from typing import Annotated, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from src.auth.jwt_utils import create_access_token, create_refresh_token, decode_token
from src.auth.security import verify_password
from src.crud.user_crud import check_if_user_registered, create_user, get_user_by_email
from src.exceptions.user_exceptions import UserNotFoundException
from src.schemas.token_schemas import (
    AuthSchema,
    SignUpResponseSchema,
    TokenSchema,
    SignUpSchema,
    RefreshTokenSchema,
)
from src.models.user import User
from src.core.db import get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/signup", response_model=SignUpResponseSchema)
async def signup(
    db: Annotated[AsyncSession, Depends(get_async_session)],
    request: SignUpSchema,
) -> Any:
    """
    User registration endpoint
    """
    try:
        await check_if_user_registered(db, request.email)
        new_user = await create_user(db, request.password, request.email)
    except UserNotFoundException | SQLAlchemyError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    access_token = create_access_token(subject=new_user.id)
    refresh_token = create_refresh_token(subject=new_user.id)

    return SignUpResponseSchema(
        id=new_user.id,
        email=new_user.email,
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


@router.post("/login", response_model=TokenSchema)
async def login_for_access_token(
    db: Annotated[AsyncSession, Depends(get_async_session)],
    user_data: AuthSchema,
) -> Any:
    try:
        user = await get_user_by_email(db, user_data.email)
    except UserNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    if not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    access_token = create_access_token(subject=user.id)
    refresh_token = create_refresh_token(subject=user.id)
    return TokenSchema(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


@router.post("/refresh", response_model=TokenSchema)
async def refresh_access_token(
    request: RefreshTokenSchema,
) -> Any:
    try:
        payload = decode_token(request.refresh_token)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    if payload.get("token_type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token payload",
        )

    access_token = create_access_token(subject=user_id)
    refresh_token = create_refresh_token(subject=user_id)
    return TokenSchema(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )
