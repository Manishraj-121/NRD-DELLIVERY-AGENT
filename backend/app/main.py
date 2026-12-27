# from . import models  # noqa: F401  # registers SQLAlchemy tables  # registers SQLAlchemy tables  # registers SQLAlchemy tables
# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from .db import Base, engine
# from .routers import webhooks, chat, ops
# from .routers.mock_tms_routes import router as mock_router


# app = FastAPI(title="Dellivery NDR Agent")
# app.add_middleware(CORSMiddleware,
#  allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Base.metadata.create_all(bind=engine)

# app.include_router(webhooks.router)
# app.include_router(chat.router)
# app.include_router(ops.router)
# app.include_router(mock_router)

# @app.get("/")
# def root():
#     return {
#         "service": "Dellivery NDR Agent",
#         "status": "ok",
#         "docs": "/docs",
#         "health": "/health",
#     }

# @app.get("/health")
# def health(): return {"ok": True}


import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from . import models  # noqa: F401
from .db import Base, engine
from .routers import webhooks, chat, ops
from .routers.mock_tms_routes import router as mock_router

app = FastAPI(title="Dellivery NDR Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(webhooks.router)
app.include_router(chat.router)
app.include_router(ops.router)
app.include_router(mock_router)


@app.get("/")
def root():
    return {"service": "Dellivery NDR Agent", "status": "ok", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    return {"ok": True}


STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
if STATIC_DIR.exists():
    assets = STATIC_DIR / "assets"
    if assets.exists():
        app.mount("/assets", StaticFiles(directory=assets), name="assets")

    @app.get("/ops")
    @app.get("/ops/{rest:path}")
    @app.get("/chat/{rest:path}")
    def serve_spa(rest: str = ""):
        index = STATIC_DIR / "index.html"
        if index.exists():
            return FileResponse(index)
        return {"error": "frontend not built"}
