from sqlalchemy.orm import Session
from .models import Resolution
from .writeback import sync_resolution

def reconcile(db: Session):
    pending = db.query(Resolution).filter(Resolution.tms_sync_status != "SYNCED").all()
    for r in pending:
        sync_resolution(db, r.id)
    return len(pending)