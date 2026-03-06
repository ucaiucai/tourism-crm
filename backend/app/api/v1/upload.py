import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile

from app.api.deps import require_roles
from app.core.config import get_settings
from app.models.user import User

router = APIRouter(prefix="/upload", tags=["文件上传"])

UPLOAD_DIR = Path(__file__).resolve().parents[3] / "app" / "uploads"
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


@router.post("", summary="上传出票截图")
async def upload_screenshot(
    file: UploadFile = File(...),
    current_user: User = Depends(require_roles("admin", "operator", "sales")),
) -> dict:
    """上传图片文件，返回可访问的 URL"""
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        return {"url": "", "error": "仅支持 jpg/png/gif/webp 格式"}
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}{suffix}"
    path = UPLOAD_DIR / name
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:  # 5MB
        return {"url": "", "error": "文件大小不能超过 5MB"}
    path.write_bytes(content)
    base = get_settings().api_v1_prefix.rstrip("/")
    url = f"{base}/uploads/{name}"
    return {"url": url}
