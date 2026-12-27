from sqlalchemy import (Column, String, Integer, Float, DateTime, Boolean,
                        Text, JSON, UniqueConstraint, ForeignKey, func)
from .db import Base

class NdrEvent(Base):
    __tablename__ = "ndr_events"
    __table_args__ = (UniqueConstraint("awb", "attempt_number", name="uq_awb_attempt"),)
    id = Column(Integer, primary_key=True)
    event_id = Column(String, unique=True, index=True)
    awb = Column(String, index=True)
    order_id = Column(String)
    brand_id = Column(String)
    attempt_number = Column(Integer, default=1)
    reason_code = Column(String)
    reason_text = Column(String)
    customer = Column(JSON)
    address = Column(JSON)
    cod_amount = Column(Float)
    ndr_at = Column(String)
    tms_raw = Column(JSON)
    created_at = Column(DateTime, server_default=func.now())

class Session(Base):
    __tablename__ = "sessions"
    id = Column(String, primary_key=True)
    ndr_event_id = Column(Integer, ForeignKey("ndr_events.id"))
    awb = Column(String, index=True)
    brand_id = Column(String)
    reason_code = Column(String)
    state = Column(String, default="INITIATED")
    language = Column(String, default="en")
    slots = Column(JSON, default=dict)
    turn_count = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    session_id = Column(String, ForeignKey("sessions.id"), index=True)
    role = Column(String)      # customer | agent | system | human
    content = Column(Text)
    template_id = Column(String)
    created_at = Column(DateTime, server_default=func.now())

class Resolution(Base):
    __tablename__ = "resolutions"
    id = Column(Integer, primary_key=True)
    session_id = Column(String, ForeignKey("sessions.id"), unique=True)
    awb = Column(String, index=True)
    resolution = Column(String)
    preferred_slot = Column(String)
    corrected_address = Column(JSON)
    customer_confirmed_cod = Column(Boolean, default=False)
    agent_summary = Column(Text)
    tms_sync_status = Column(String, default="PENDING")  # PENDING|SYNCED|DEAD_LETTER
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())

class BrandConfig(Base):
    __tablename__ = "brand_config"
    brand_id = Column(String, primary_key=True)
    enabled = Column(Boolean, default=True)
    languages = Column(JSON, default=lambda: ["en", "hi"])
    escalation_contact = Column(String, default="ops@dellivery.ai")
    allowed_reasons = Column(JSON, default=lambda: ["UNREACHABLE", "WRONG_ADDRESS", "NOT_ORDERED"])

class OptOut(Base):
    __tablename__ = "opt_outs"
    phone = Column(String, primary_key=True)
    created_at = Column(DateTime, server_default=func.now())

class ConsentLog(Base):
    __tablename__ = "consent_log"
    id = Column(Integer, primary_key=True)
    phone = Column(String, index=True)
    brand_id = Column(String)
    action = Column(String)
    created_at = Column(DateTime, server_default=func.now())

class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(Integer, primary_key=True)
    session_id = Column(String, index=True)
    actor = Column(String)
    action = Column(String)
    detail = Column(JSON)
    created_at = Column(DateTime, server_default=func.now())