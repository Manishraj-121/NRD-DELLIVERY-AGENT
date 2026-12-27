import time, logging, httpx
from sqlalchemy.orm import Session
from .models import Resolution
from .config import settings

log = logging.getLogger("writeback")

def sync_resolution(db: Session, resolution_id: int, max_retries: int = 5):
    res = db.get(Resolution, resolution_id)
    if not res or res.tms_sync_status == "SYNCED":
        return
    payload = {
        "session_id": res.session_id,
        "awb": res.awb,
        "resolution": res.resolution,
        "preferred_slot": res.preferred_slot,
        "corrected_address": res.corrected_address,
        "customer_confirmed_cod": res.customer_confirmed_cod,
        "agent_summary": res.agent_summary,
    }
    url = f"{settings.TMS_BASE_URL}/resolve"
    delay = 1
    for attempt in range(max_retries):
        try:
            r = httpx.post(url, json=payload, timeout=10)
            res.retry_count += 1
            if r.status_code < 300:
                res.tms_sync_status = "SYNCED"
                db.commit()
                return
        except Exception as e:
            log.warning("writeback attempt %s failed: %s", attempt + 1, e)
        time.sleep(delay)
        delay = min(delay * 2, 30)
    res.tms_sync_status = "DEAD_LETTER"
    db.commit()
    log.error("write-back dead-lettered for session %s", res.session_id)