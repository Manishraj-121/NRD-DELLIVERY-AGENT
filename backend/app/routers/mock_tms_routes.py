from fastapi import APIRouter, Request
from datetime import datetime, timezone, timedelta
import uuid, random

router = APIRouter(prefix="/mock-tms")
_STORE = {"orders": {}, "ndrs": [], "resolutions": []}

REASONS = ["UNREACHABLE", "UNREACHABLE", "WRONG_ADDRESS", "WRONG_ADDRESS", "NOT_ORDERED", "REFUSED"]
NAMES = ["Ravi", "Priya", "Arjun", "Meena", "Karan", "Sneha", "Vikram", "Aarti", "Rohan", "Nisha"]

# Mostly English; add a few other languages for multilingual testing
LANG_POOL = ["en"] * 8 + ["hi", "ta", "te", "bn", "mr"]

def seed_mock(n=50):
    _STORE["orders"].clear()
    _STORE["ndrs"].clear()
    now = datetime.now(timezone.utc)
    for i in range(n):
        awb = f"DLV{200000 + i}"
        reason = random.choice(REASONS)
        lang = random.choice(LANG_POOL)
        _STORE["orders"][awb] = {"awb": awb, "status": "NDR_OPEN", "brand_id": f"brand_{i % 3}"}
        _STORE["ndrs"].append({
            "event_id": str(uuid.uuid4()),
            "awb": awb,
            "order_id": f"ORD-{10000 + i}",
            "brand_id": f"brand_{i % 3}",
            "attempt_number": 1,
            "reason_code": reason,
            "reason_text": f"Courier note: {reason.lower()}",
            "customer": {
                "phone": f"+9198{i:08d}",
                "name": random.choice(NAMES),
                "language_hint": lang,
            },
            "address": {"line1": f"{i} MG Road", "pin": "560001", "city": "Bengaluru"},
            "cod_amount": random.choice([499, 999, 1299, 1999]),
            "ndr_at": (now - timedelta(minutes=i)).isoformat(),
            "tms_raw": {},
        })

@router.get("/ndr")
def list_ndr(since: str = ""):
    return {"items": [n for n in _STORE["ndrs"] if n["ndr_at"] > since]}

@router.get("/orders/{awb}")
def get_order(awb: str):
    return _STORE["orders"].get(awb, {})

@router.post("/resolve")
async def resolve(payload: dict, request: Request):
    _STORE["resolutions"].append(payload)
    awb = payload.get("awb")
    if awb in _STORE["orders"]:
        _STORE["orders"][awb]["status"] = payload.get("resolution", "RESOLVED")
    return {"ok": True, "idempotency_key": payload.get("session_id")}

@router.post("/emit")
def emit(n: int = 1):
    from ..seed import make_synthetic_ndr
    out = [make_synthetic_ndr(i) for i in range(n)]
    _STORE["ndrs"].extend(out)
    return {"emitted": n}

@router.get("/resolutions")
def resolutions():
    return _STORE["resolutions"]