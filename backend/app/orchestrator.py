import uuid
from sqlalchemy.orm import Session
from .models import NdrEvent, Session, Message, Resolution, BrandConfig, OptOut, AuditLog
from .schemas import TmsNdrPayload
from .security import make_chat_token
from .templates import render_template
from .llm import get_provider
from .llm.rule_based import RuleBasedProvider
from .playbooks import slots_complete, resolution_for
from .state_machine import can_transition
from .config import settings

SYSTEM_PROMPT = """You are Dellivery's AI delivery resolution agent.
NDR reason: {reason}. Current language: {lang}.
Help the customer resolve their failed delivery politely and naturally.
Always reply in the customer's language.
If the customer asks where their delivery/order/product is, explain the failed attempt and ask when to redeliver (today or tomorrow).
If they want to cancel or say they didn't order it, confirm before cancelling.
NEVER promise refunds or discounts.
Return valid JSON only."""

QUESTION_WORDS = ["why", "what", "where", "how", "when", "kaha", "kyu", "क्यों", "कहाँ", "எங்கே", "எப்படி", "ఎక్కడ", "ఎందుకు", "কোথায়", "কেন", "कुठे", "का"]
WANT_ORDER_WORDS = ["i want this order", "want my order", "want delivery", "keep my order", "don't cancel", "do not cancel", "dont cancel", "रद्द मत", "रद्द नको"]


def ingest_ndr(db: Session, payload: TmsNdrPayload) -> str:
    existing = db.query(NdrEvent).filter_by(
        awb=payload.awb, attempt_number=payload.attempt_number
    ).first()
    if existing:
        return "duplicate"

    ev = NdrEvent(
        event_id=payload.event_id or str(uuid.uuid4()),
        awb=payload.awb,
        order_id=payload.order_id,
        brand_id=payload.brand_id,
        attempt_number=payload.attempt_number,
        reason_code=payload.reason_code,
        reason_text=payload.reason_text,
        customer=payload.customer.model_dump(),
        address=payload.address.model_dump(),
        cod_amount=payload.cod_amount,
        ndr_at=payload.ndr_at,
        tms_raw=payload.tms_raw,
    )
    db.add(ev)
    db.flush()

    if db.query(OptOut).filter_by(phone=payload.customer.phone).first():
        _audit(db, None, "system", "SKIP_OPTOUT", {"awb": payload.awb})
        db.commit()
        return "optout"

    brand = db.get(BrandConfig, payload.brand_id)
    if brand and (not brand.enabled or payload.reason_code not in brand.allowed_reasons):
        _audit(db, None, "system", "SKIP_CONFIG", {"awb": payload.awb})
        db.commit()
        return "skipped"

    if payload.reason_code == "REFUSED":
        _audit(db, None, "system", "SKIP_REFUSED_HANDOFF", {"awb": payload.awb})
        db.commit()
        return "refused"

    sid = f"ses_{uuid.uuid4().hex[:12]}"
    sess = Session(
        id=sid,
        ndr_event_id=ev.id,
        awb=payload.awb,
        brand_id=payload.brand_id,
        reason_code=payload.reason_code,
        state="INITIATED",
        language=payload.customer.language_hint or "en",
        slots={},
    )
    db.add(sess)
    db.flush()

    link = f"{settings.CHAT_BASE_URL}/{make_chat_token(sid, payload.awb)}"
    text = render_template(
        payload.reason_code,
        sess.language,
        {
            "name": payload.customer.name or "there",
            "order": payload.order_id,
            "cod": int(payload.cod_amount),
            "link": link,
        },
    )
    _transition(db, sess, "OUTBOUND_SENT")
    db.add(Message(session_id=sid, role="agent", content=text, template_id=payload.reason_code))
    _transition(db, sess, "AWAITING_REPLY")
    _audit(db, sid, "agent", "OUTBOUND_SENT", {"reason": payload.reason_code})
    db.commit()
    return sid


def handle_inbound(db: Session, token_payload: dict, text: str) -> dict:
    sid = token_payload.get("sid")
    sess = db.get(Session, sid)
    if not sess:
        return {"error": "session not found", "reply": "Session not found.", "state": "UNKNOWN"}

    lower = text.strip().lower()
    db.add(Message(session_id=sid, role="customer", content=text))
    sess.turn_count += 1

    # --- Follow-up handling AFTER session is already RESOLVED ---
    if sess.state == "RESOLVED":
        if any(w in lower for w in WANT_ORDER_WORDS):
            # Customer actually wants the order — reopen as clarifying/redeliver
            if can_transition(sess.state, "CLARIFYING"):
                _transition(db, sess, "CLARIFYING")
            sess.slots["not_ordered_action"] = "investigate"
            reply = (
                "I understand — we will NOT cancel your order. "
                "Would you like redelivery today or tomorrow?"
            )
            db.add(Message(session_id=sid, role="agent", content=reply))
            db.commit()
            return {"reply": reply, "state": sess.state}

        if any(w in lower for w in QUESTION_WORDS):
            if sess.reason_code == "NOT_ORDERED":
                reply = (
                    "Your order was marked cancelled because the selected action was cancel. "
                    "If you want to keep it, tell me 'i want this order' and we will arrange redelivery."
                )
            elif sess.reason_code == "UNREACHABLE":
                reply = "Your delivery was rescheduled based on your selected slot."
            elif sess.reason_code == "WRONG_ADDRESS":
                reply = "Your delivery address was updated and redelivery is scheduled."
            else:
                reply = "Your delivery issue has been resolved. Is there anything else I can help with?"
            db.add(Message(session_id=sid, role="agent", content=reply))
            db.commit()
            return {"reply": reply, "state": sess.state}

        # Any other message after RESOLVED still gets a polite answer, not stuck
        reply = "This delivery issue is already resolved. Reply 'i want this order' if you want to reopen it."
        db.add(Message(session_id=sid, role="agent", content=reply))
        db.commit()
        return {"reply": reply, "state": sess.state}

    # --- Normal flow for active sessions ---
    system = SYSTEM_PROMPT.format(reason=sess.reason_code, lang=sess.language)
    history = [
        {"role": m.role, "content": m.content}
        for m in db.query(Message).filter_by(session_id=sid).order_by(Message.id)
    ]

    provider = get_provider()
    try:
        decision = provider.complete(system, history, {}) or {}
    except Exception as e:
        # Never show raw API errors (429, invalid key, network) to customer
        print(f"[LLM fallback] {type(e).__name__}: {e}")
        decision = RuleBasedProvider().complete(system, history, {}) or {}

    if decision.get("language"):
        sess.language = decision["language"]
    for k, v in (decision.get("slot_updates") or {}).items():
        if v is not None:
            sess.slots[k] = v

    # Escalation or turn limit (higher tolerance now: MAX_TURNS = 6 in config.py)
    if decision.get("escalate") or sess.turn_count >= settings.MAX_TURNS:
        if can_transition(sess.state, "HANDOFF_TO_HUMAN"):
            _transition(db, sess, "HANDOFF_TO_HUMAN")
        reply = (decision.get("reply_text") or "").strip() or "Connecting you to a human agent."
        db.add(Message(session_id=sid, role="agent", content=reply))
        db.commit()
        return {"reply": reply, "state": sess.state}

    # Resolution check — only resolves when slots are genuinely complete
    if slots_complete(sess.reason_code, sess.slots):
        if can_transition(sess.state, "RESOLVED"):
            _transition(db, sess, "RESOLVED")
        res = Resolution(
            session_id=sid,
            awb=sess.awb,
            resolution=resolution_for(sess.reason_code, sess.slots),
            preferred_slot=sess.slots.get("slot_time"),
            corrected_address=sess.slots.get("address"),
            customer_confirmed_cod=bool(sess.slots.get("cod_confirm")),
            agent_summary=f"Resolved via chat: {sess.slots}",
        )
        db.add(res)
        db.commit()

        from .writeback import sync_resolution
        sync_resolution(db, res.id)

        reply = (decision.get("reply_text") or "").strip() or "Confirmed. Thank you!"
        db.add(Message(session_id=sid, role="agent", content=reply))
        db.commit()
        return {"reply": reply, "state": sess.state}

    # Clarifying / follow-up — keep session open
    if can_transition(sess.state, "CLARIFYING"):
        _transition(db, sess, "CLARIFYING")
    reply = (decision.get("reply_text") or "").strip() or "Could you clarify?"
    db.add(Message(session_id=sid, role="agent", content=reply))
    db.commit()
    return {"reply": reply, "state": sess.state}


def _transition(db, sess, target):
    if not can_transition(sess.state, target):
        raise ValueError(f"illegal {sess.state} -> {target}")
    sess.state = target


def _audit(db, sid, actor, action, detail):
    db.add(AuditLog(session_id=sid, actor=actor, action=action, detail=detail))