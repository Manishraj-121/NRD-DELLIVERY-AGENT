from ..config import settings
from .rule_based import RuleBasedProvider

def get_provider():
    if settings.LLM_PROVIDER in ("openai", "groq") and (settings.GROQ_API_KEY or settings.OPENAI_API_KEY):
        from .openai_provider import OpenAIProvider
        return OpenAIProvider()
    return RuleBasedProvider()
