import uuid
from app.db import SessionLocal, Base, engine
from app.schemas import TmsNdrPayload, Customer, Address
from app.orchestrator import ingest_ndr

def _payload(awb="DLV1"):
    return TmsNdrPayload(awb=awb, order_id="O1", brand_id="brand_0", attempt_number=1,
                         reason_code="UNREACHABLE", reason_text="t",
                         customer=Customer(phone="+919800000000", name="A", language_hint="en"),
                         address=Address(line1="x", pin="560001", city="B"), cod_amount=999,
                         ndr_at="2026-01-01T00:00:00Z")

def test_duplicate_is_noop():
    Base.metadata.create_all(bind=engine); db = SessionLocal()
    p = _payload(awb=f"DLV{uuid.uuid4().hex[:6]}")
    r1 = ingest_ndr(db, p); r2 = ingest_ndr(db, p)
    assert r1 != "duplicate" and r2 == "duplicate"
    db.close()