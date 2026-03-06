from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, require_roles
from app.core.exceptions import AppException
from app.crud.scenic_spot import count_bookings_by_scenic_spot, get_scenic_spot, list_scenic_spots
from app.models.scenic_spot import ScenicSpot
from app.models.user import User
from app.schemas.scenic_spot import ScenicSpotCreate, ScenicSpotRead

router = APIRouter(prefix="/scenic-spots", tags=["景点管理"])


@router.get("", response_model=list[ScenicSpotRead])
def get_spots(
    _: User = Depends(require_roles("admin", "operator", "sales", "viewer")),
    db: Session = Depends(get_db_session),
) -> list[ScenicSpot]:
    return list_scenic_spots(db)


@router.post("", response_model=ScenicSpotRead)
def create_spot(
    payload: ScenicSpotCreate,
    _: User = Depends(require_roles("admin", "operator")),
    db: Session = Depends(get_db_session),
) -> ScenicSpot:
    scenic_spot = ScenicSpot(**payload.model_dump())
    db.add(scenic_spot)
    db.commit()
    db.refresh(scenic_spot)
    return scenic_spot


@router.delete("/{scenic_spot_id}")
def delete_spot(
    scenic_spot_id: int,
    _: User = Depends(require_roles("admin", "operator")),
    db: Session = Depends(get_db_session),
) -> dict:
    scenic_spot = get_scenic_spot(db, scenic_spot_id)
    if not scenic_spot:
        raise AppException("景点不存在", 404)
    if count_bookings_by_scenic_spot(db, scenic_spot_id) > 0:
        raise AppException("该景点下存在业务单，无法删除")
    db.delete(scenic_spot)
    db.commit()
    return {"message": "删除成功"}
