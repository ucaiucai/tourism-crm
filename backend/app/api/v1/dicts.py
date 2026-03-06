from fastapi import APIRouter

from app.schemas.common import DictOption

router = APIRouter(prefix="/dicts", tags=["字典配置"])

TICKET_STATUS_OPTIONS = [
    DictOption(label="待出票", value="pending"),
    DictOption(label="已出票", value="issued"),
    DictOption(label="出票失败", value="failed"),
    DictOption(label="已退票", value="refunded"),
]

PROCESSING_STATUS_OPTIONS = [
    DictOption(label="新建", value="new"),
    DictOption(label="处理中", value="processing"),
    DictOption(label="待确认", value="waiting_confirm"),
    DictOption(label="已完成", value="done"),
    DictOption(label="已关闭", value="closed"),
]


@router.get("/statuses")
def get_status_dicts() -> dict[str, list[DictOption]]:
    return {
        "ticket_status": TICKET_STATUS_OPTIONS,
        "processing_status": PROCESSING_STATUS_OPTIONS,
    }
