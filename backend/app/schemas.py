from pydantic import BaseModel
from typing import Any, Optional, Literal

ReasonCode = Literal["UNREACHABLE", "WRONG_ADDRESS", "NOT_ORDERED", "REFUSED", "OTHER"]

class Customer(BaseModel):
    phone: str
    name: Optional[str] = ""
    language_hint: Optional[str] = "en"

class Address(BaseModel):
    line1: Optional[str] = ""
    pin: Optional[str] = ""
    city: Optional[str] = ""

class TmsNdrPayload(BaseModel):
    event_id: Optional[str] = None
    awb: str
    order_id: str
    brand_id: str
    attempt_number: int = 1
    reason_code: ReasonCode
    reason_text: str = ""
    customer: Customer
    address: Address
    cod_amount: float = 0.0
    ndr_at: str = ""
    tms_raw: dict[str, Any] = {}

class ChatInbound(BaseModel):
    token: str
    text: str

class SlotUpdate(BaseModel):
    slot_time: Optional[str] = None
    address: Optional[dict] = None
    pin: Optional[str] = None
    cod_confirm: Optional[bool] = None
    refusal_reason: Optional[str] = None
    not_ordered_action: Optional[str] = None

class LLMDecision(BaseModel):
    intent: str
    language: str
    slot_updates: SlotUpdate = SlotUpdate()
    escalate: bool = False
    reply_text: str = ""