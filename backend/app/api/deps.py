from collections.abc import Callable

from fastapi import Depends, Header, status
import jwt
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.core.security import decode_token
from app.crud.user import get_user_by_id
from app.db.session import get_db
from app.models.user import User


def get_db_session(db: Session = Depends(get_db)) -> Session:
    return db


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db_session),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise AppException("未提供有效的认证信息", status.HTTP_401_UNAUTHORIZED)

    token = authorization.replace("Bearer ", "", 1)
    try:
        payload = decode_token(token)
    except jwt.PyJWTError as exc:
        raise AppException("认证信息已失效，请重新登录", status.HTTP_401_UNAUTHORIZED) from exc
    if payload.get("type") != "access":
        raise AppException("access_token 无效", status.HTTP_401_UNAUTHORIZED)

    user = get_user_by_id(db, int(payload["sub"]))
    if not user:
        raise AppException("用户不存在", status.HTTP_404_NOT_FOUND)
    return user


def require_roles(*role_codes: str) -> Callable[[User], User]:
    def dependency(user: User = Depends(get_current_user)) -> User:
        current_role_codes = {role.code for role in user.roles}
        if role_codes and not current_role_codes.intersection(role_codes):
            raise AppException("当前用户没有操作权限", status.HTTP_403_FORBIDDEN)
        return user

    return dependency
