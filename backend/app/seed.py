import random, uuid
from datetime import datetime, timezone
from .db import SessionLocal, Base, engine
from . import models  # noqa: F401
from .models import BrandConfig, NdrEvent
from .routers.mock_tms_routes import seed_mock

NAMES = ["Ravi", "Priya", "Arjun", "Meena", "Karan", "Sneha", "Vikram", "Aarti", "Rohan", "Nisha"]
LANG_POOL = ["en"] * 8 + ["hi", "ta", "te", "bn", "mr"]
REASONS = ["UNREACHABLE", "UNREACHABLE", "WRONG_ADDRESS", "WRONG_ADDRESS", "NOT_ORDERED", "REFUSED"]

def make_synthetic_ndr(i: int) -> dict:
    return {
        "event_id": str(uuid.uuid4()),
        "awb": f"DLV{300000 + i}",
        "order_id": f"ORD-{20000 + i}",
        "brand_id": f"brand_{i % 3}",
        "attempt_number": 1,
        "reason_code": random.choice(REASONS),
        "reason_text": "synthetic bulk NDR",
        "customer": {
            "phone": f"+9197{i:08d}",
            "name": random.choice(NAMES),
            "language_hint": random.choice(LANG_POOL),
        },
        "address": {"line1": f"{i} MG Road", "pin": "560001", "city": "Bengaluru"},
        "cod_amount": random.choice([499, 999, 1299, 1999]),
        "ndr_at": datetime.now(timezone.utc).isoformat(),
        "tms_raw": {},
    }

def run():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    for i in range(3):
        bid = f"brand_{i}"
        if not db.get(BrandConfig, bid):
            db.add(BrandConfig(
                brand_id=bid,
                enabled=True,
                languages=["en", "hi", "ta", "te", "bn", "mr"],
                allowed_reasons=["UNREACHABLE", "WRONG_ADDRESS", "NOT_ORDERED"],
            ))
    db.commit()
    db.close()
    seed_mock(50)
    print("Seeded 3 brands + 50 mock NDRs (English-weighted) at /mock-tms/ndr")

if __name__ == "__main__":
    run()