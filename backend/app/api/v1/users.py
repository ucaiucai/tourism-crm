from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, require_roles
from app.core.security import get_password_hash
from app.crud.user import get_roles_by_codes, list_users
from app.models.user import User
from app.schemas.user import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["用户管理"])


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
