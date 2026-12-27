import json, httpx
from .base import LLMProvider
from ..config import settings

class OpenAIProvider(LLMProvider):
    def complete(self, system: str, messages: list[dict], schema: dict) -> dict:
        api_key = getattr(settings, "GROQ_API_KEY", "") or settings.OPENAI_API_KEY
        if not api_key:
            raise RuntimeError("GROQ_API_KEY / OPENAI_API_KEY not set")

        base_url = getattr(settings, "GROQ_BASE_URL", "") or "https://api.groq.com/openai/v1"
        model = getattr(settings, "GROQ_MODEL", "") or "llama-3.3-70b-versatile"

        ROLE_MAP = {
            "customer": "user",
            "agent": "assistant",
            "human": "user",
            "system": "system",
            "user": "user",
            "assistant": "assistant",
        }

        trimmed = []
        for m in messages[-8:]:
            role = ROLE_MAP.get(str(m.get("role", "")).lower(), "user")
            content = str(m.get("content", "") or "").strip()
            if content:
                trimmed.append({"role": role, "content": content})

        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        system
                        + "\nRespond ONLY with valid JSON matching:\n"
                        + '{"intent":"greeting|slot|address|cancel|investigate|confirm|escalate|clarify|question",'
                        + '"language":"en|hi|ta|te|bn|mr",'
                        + '"slot_updates":{"slot_time":null,"address":null,"pin":null,"cod_confirm":null,"refusal_reason":null,"not_ordered_action":null},'
                        + '"escalate":false,"reply_text":"..."}\n'
                        + "Rules:\n"
                        + "- Reply naturally in the SAME language the customer used.\n"
                        + "- If customer says hi/hello or asks where their delivery is, reply politely and ask when to redeliver (today/tomorrow).\n"
                        + "- If customer says today/tomorrow, set slot_time and cod_confirm=true.\n"
                        + "- If customer says cancel/didn't order, set not_ordered_action='cancel'.\n"
                        + "- If customer says investigate/fraud, set not_ordered_action='investigate'.\n"
                        + "- If customer confirms address, set address and pin.\n"
                        + "- If angry/refund/lawyer/police, set escalate=true.\n"
                        + "- NEVER promise refunds or discounts.\n"
                        + "- reply_text must never be empty."
                    ),
                },
                *trimmed,
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2,
        }

        r = httpx.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json=payload,
            timeout=30,
        )
        if r.status_code >= 400:
            raise RuntimeError(f"LLM error {r.status_code}: {r.text}")

        return json.loads(r.json()["choices"][0]["message"]["content"])