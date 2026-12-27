from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from ..models import Session as ChatSession, Message, Resolution
from ..reconcile import reconcile
from ..security import make_chat_token
from ..config import settings

router = APIRouter(prefix="/ops")


@router.get("/sessions")
def list_sessions(db: Session = Depends(get_db)):
    rows = db.query(ChatSession).order_by(ChatSession.created_at.desc()).limit(200).all()
    return [
        {
            "id": s.id,
            "awb": s.awb,
            "brand": s.brand_id,
            "reason": s.reason_code,
            "state": s.state,
            "language": s.language,
            "turns": s.turn_count,
        }
        for s in rows
    ]


@router.get("/sessions/{sid}")
def get_session(sid: str, db: Session = Depends(get_db)):
    s = db.get(ChatSession, sid)
    if not s:
        return {"error": "session not found"}

    msgs = [
        {"role": m.role, "content": m.content, "at": str(m.created_at)}
        for m in db.query(Message).filter_by(session_id=sid).order_by(Message.id)
    ]

    chat_url = f"{settings.CHAT_BASE_URL}/{make_chat_token(s.id, s.awb)}"

    return {
        "session": {
            "id": s.id,
            "awb": s.awb,
            "brand_id": s.brand_id,
            "reason_code": s.reason_code,
            "state": s.state,
            "language": s.language,
            "slots": s.slots,
            "chat_url": chat_url,
        },
        "messages": msgs,
    }


@router.get("/analytics")
def analytics(db: Session = Depends(get_db)):
    from sqlalchemy import func
    total = db.query(func.count(ChatSession.id)).scalar() or 0
    resolved = db.query(func.count(ChatSession.id)).filter(ChatSession.state == "RESOLVED").scalar() or 0
    handoff = db.query(func.count(ChatSession.id)).filter(ChatSession.state == "HANDOFF_TO_HUMAN").scalar() or 0
    return {
        "total": total,
        "resolved": resolved,
        "handoff": handoff,
        "rupees_recovered": resolved * 175,
    }


@router.post("/reconcile")
def run_reconcile(db: Session = Depends(get_db)):
    return {"pending": reconcile(db)}