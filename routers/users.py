from pydantic import BaseModel, EmailStr, Field, ConfigDict
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_session
from models import User
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

router = APIRouter(prefix="/auth", tags=["auth"])


class UserCreate(BaseModel):
    nickname: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nickname: str
    email: EmailStr
    role: str


class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6, max_length=72)


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    data: UserCreate,
    db: AsyncSession = Depends(get_async_session)
):
    existing = await db.scalar(
        select(User).where(
            or_(User.nickname == data.nickname,
                User.email == data.email)
        )
    )

    if existing:
        raise HTTPException(400, "User already exists")

    if len(data.password.encode("utf-8")) > 72:
        raise HTTPException(400, "Password is too long")

    user = User(
        nickname=data.nickname,
        email=data.email,
        hashed_password=hash_password(data.password),
        role="user"
    )

    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(400, "User already exists")

    await db.refresh(user)
    return user


@router.post("/login")
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_async_session)
):
    user = await db.scalar(
        select(User).where(User.nickname == form.username)
    )

    if (
        not user
        or len(form.password.encode("utf-8")) > 72
        or not verify_password(form.password, user.hashed_password)
    ):
        raise HTTPException(401, "Invalid login or password")

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer"
    }


@router.get("/me", response_model=UserResponse)
async def me(user: User = Depends(get_current_user)):
    return user


@router.post("/change-password")
async def change_password(
    data: PasswordChange,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    if (
        len(data.old_password.encode("utf-8")) > 72
        or not verify_password(data.old_password, user.hashed_password)
    ):
        raise HTTPException(400, "Incorrect old password")

    if len(data.new_password.encode("utf-8")) > 72:
        raise HTTPException(400, "Password is too long")

    user.hashed_password = hash_password(data.new_password)
    await db.commit()

    return {"message": "Password changed successfully"}
