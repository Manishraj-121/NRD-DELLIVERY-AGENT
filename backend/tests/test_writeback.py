from app.models import Resolution
from app.db import SessionLocal, Base, engine

def test_resolution_persists():
    Base.metadata.create_all(bind=engine); db = SessionLocal()
    r = Resolution(session_id="s1", awb="DLV1", resolution="REDELIVER")
    db.add(r); db.commit()
    assert db.query(Resolution).filter_by(session_id="s1").first() is not None
    db.close()