from . import models  # noqa: F401  # registers SQLAlchemy tables  # registers SQLAlchemy tables  # registers SQLAlchemy tables
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import Base, engine
from .routers import webhooks, chat, ops
from .routers.mock_tms_routes import router as mock_router


app = FastAPI(title="Dellivery NDR Agent")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

Base.metadata.create_all(bind=engine)

app.include_router(webhooks.router)
app.include_router(chat.router)
app.include_router(ops.router)
app.include_router(mock_router)

@app.get("/health")
def health(): return {"ok": True}
