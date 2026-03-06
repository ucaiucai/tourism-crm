from fastapi import APIRouter

from app.api.v1 import auth, bookings, dashboard, dicts, scenic_spots, upload, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(upload.router)
api_router.include_router(users.router)
api_router.include_router(scenic_spots.router)
api_router.include_router(bookings.router)
api_router.include_router(dicts.router)
