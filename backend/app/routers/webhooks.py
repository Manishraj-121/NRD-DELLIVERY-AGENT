from fastapi import APIRouter, Request, HTTPException, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from ..security import verify_webhook_signature
from ..tms_adapter import normalize_ndr
from ..orchestrator import ingest_ndr

router = APIRouter()

@router.post("/webhooks/ndr")
async def ndr_webhook(request: Request, db: Session = Depends(get_db)):
    body = await request.body()
    sig = request.headers.get("X-Signature", "")
    if not verify_webhook_signature(body, sig):
        raise HTTPException(401, "bad signature")
    payload = normalize_ndr(await request.json())
    result = ingest_ndr(db, payload)
    return {"status": result}