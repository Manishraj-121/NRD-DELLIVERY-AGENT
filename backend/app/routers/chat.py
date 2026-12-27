from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from ..security import decode_chat_token
from ..schemas import ChatInbound
from ..orchestrator import handle_inbound
from ..models import Session, Message

router = APIRouter()

@router.get("/chat/{token}")
def chat_init(token: str, db: Session = Depends(get_db)):
    payload = decode_chat_token(token)
    if not payload: return {"error": "invalid token"}
    sess = db.query(Session).get(payload["sid"])
    if not sess: return {"error": "not found"}
    msgs = [{"role": m.role, "content": m.content}
            for m in db.query(Message).filter_by(session_id=sess.id).order_by(Message.id)]
    return {"session_id": sess.id, "state": sess.state, "language": sess.language,
            "reason": sess.reason_code, "messages": msgs}

@router.post("/chat/message")
def chat_message(body: ChatInbound, db: Session = Depends(get_db)):
    payload = decode_chat_token(body.token)
    if not payload: return {"error": "invalid token"}
    return handle_inbound(db, payload, body.text)