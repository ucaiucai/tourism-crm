from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, require_roles
from app.core.exceptions import AppException
from app.core.security import get_password_hash
from app.crud.user import (
    count_bookings_owned_by_user,
    get_roles_by_codes,
    get_user_by_id,
    get_user_by_username,
    list_users,
)
from app.models.user import User
from app.schemas.user import UserCreate, UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["用户管理"])


def _user_to_read(user: User) -> UserRead:
    return UserRead(
        id=user.id,
        username=user.username,
        real_name=user.real_name,
        phone=user.phone,
        status=user.status,
        role_codes=[role.code for role in user.roles],
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.get("", response_model=list[UserRead])
def get_users(
    _: User = Depends(require_roles("admin", "operator", "sales", "viewer")),
    db: Session = Depends(get_db_session),
) -> list[UserRead]:
    users = list_users(db)
    return [
        UserRead(
            id=user.id,
            username=user.username,
            real_name=user.real_name,
            phone=user.phone,
            status=user.status,
            role_codes=[role.code for role in user.roles],
            created_at=user.created_at,
            updated_at=user.updated_at,
        )
        for user in users
    ]


@router.post("", response_model=UserRead)
def create_user(
    payload: UserCreate,
    _: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db_session),
) -> UserRead:
    if get_user_by_username(db, payload.username):
        raise AppException("账号已存在")
    user = User(
        username=payload.username,
        password_hash=get_password_hash(payload.password),
        real_name=payload.real_name,
        phone=payload.phone,
        status=payload.status,
    )
    user.roles = get_roles_by_codes(db, payload.role_codes)
    db.add(user)
    db.commit()
    db.refresh(user)
    return _user_to_read(user)


@router.put("/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    payload: UserUpdate,
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db_session),
) -> UserRead:
    user = get_user_by_id(db, user_id)
    if not user:
        raise AppException("用户不存在", 404)
    dump = payload.model_dump(exclude_none=True)
    if "password" in dump:
        user.password_hash = get_password_hash(dump.pop("password"))
    if "role_codes" in dump:
        user.roles = get_roles_by_codes(db, dump["role_codes"])
        dump.pop("role_codes")
    for k, v in dump.items():
        setattr(user, k, v)
    db.commit()
    db.refresh(user)
    return _user_to_read(user)


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db_session),
) -> dict:
    if user_id == current_user.id:
        raise AppException("不能删除当前登录用户")
    user = get_user_by_id(db, user_id)
    if not user:
        raise AppException("用户不存在", 404)
    if count_bookings_owned_by_user(db, user_id) > 0:
        raise AppException("该用户负责的业务单存在，无法删除")
    db.delete(user)
    db.commit()
    return {"message": "删除成功"}
