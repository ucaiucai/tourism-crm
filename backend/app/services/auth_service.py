from fastapi import status
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.crud.user import get_user_by_id, get_user_by_username
from app.models.user import User
from app.schemas.auth import CurrentUserResponse, TokenResponse


def authenticate_user(db: Session, username: str, password: str) -> User:
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.password_hash):
        raise AppException("用户名或密码错误", status.HTTP_401_UNAUTHORIZED)
    if user.status != "enabled":
        raise AppException("当前账号已被禁用", status.HTTP_403_FORBIDDEN)
    return user


def build_token_response(user: User) -> TokenResponse:
    subject = str(user.id)
    return TokenResponse(
        access_token=create_access_token(subject),
        refresh_token=create_refresh_token(subject),
    )


def refresh_access_token(db: Session, refresh_token: str) -> TokenResponse:
    payload = decode_token(refresh_token)
    if payload.get("type") != "refresh":
        raise AppException("refresh_token 无效", status.HTTP_401_UNAUTHORIZED)
    user = get_user_by_id(db, int(payload["sub"]))
    if not user:
        raise AppException("用户不存在", status.HTTP_404_NOT_FOUND)
    return build_token_response(user)


def get_current_user_payload(user: User) -> CurrentUserResponse:
    return CurrentUserResponse(
        id=user.id,
        username=user.username,
        real_name=user.real_name,
        phone=user.phone,
        roles=[role.code for role in user.roles],
    )
