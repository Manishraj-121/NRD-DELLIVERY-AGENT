"""Anti-corruption layer. Swap ONLY this file for Dellivery's real TMS."""
import httpx
from .config import settings
from .schemas import TmsNdrPayload

def normalize_ndr(raw: dict) -> TmsNdrPayload:
    # Real TMS: map its field names here. Mock TMS already matches our schema.
    return TmsNdrPayload(**raw)

async def write_resolution(resolution: dict) -> bool:
    url = f"{settings.TMS_BASE_URL}/resolve"
    try:
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.post(url, json=resolution)
            return r.status_code < 300
    except Exception:
        return False

async def fetch_ndrs_since(cursor: str) -> list[dict]:
    url = f"{settings.TMS_BASE_URL}/ndr"
    async with httpx.AsyncClient(timeout=10) as c:
        r = await c.get(url, params={"since": cursor})
        r.raise_for_status()
        return r.json().get("items", [])