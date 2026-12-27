import hmac, hashlib, base64, json, time
from jose import jwt, JWTError
from .config import settings

ALGO = "HS256"

def verify_webhook_signature(body: bytes, signature: str) -> bool:
    expected = hmac.new(settings.WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature or "")

def make_chat_token(session_id: str, awb: str) -> str:
    payload = {"sid": session_id, "awb": awb, "exp": int(time.time()) + 86400}
    return jwt.encode(payload, settings.WEBHOOK_SECRET, algorithm=ALGO)

def decode_chat_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.WEBHOOK_SECRET, algorithms=[ALGO])
    except JWTError:
        return {}