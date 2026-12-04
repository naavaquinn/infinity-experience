from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.destination_management import router as destination_management_router
from app.api.v1.destinations import router as destinations_router
from app.api.v1.experiences import router as experiences_router
from app.api.v1.management import router as management_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(destinations_router)
api_router.include_router(experiences_router)
api_router.include_router(management_router)
api_router.include_router(destination_management_router)
