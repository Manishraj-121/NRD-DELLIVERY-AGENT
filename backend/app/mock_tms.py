"""Mock TMS: emits NDRs, accepts resolutions. Used for local demo."""
from fastapi import APIRouter, Request
from .routers.mock_tms_routes import router as mock_router
router = mock_router