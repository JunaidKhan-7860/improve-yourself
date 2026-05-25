from flask import current_app

from app.services.ai.providers.base import AIProvider
from app.services.ai.providers.local import LocalCoachProvider
from app.services.ai.providers.openai_provider import OpenAIProvider


def get_provider() -> AIProvider:
    name = current_app.config.get('AI_PROVIDER', 'local')
    if name == 'openai' and current_app.config.get('OPENAI_API_KEY'):
        return OpenAIProvider()
    # Future: gemini, claude, deepseek adapters
    return LocalCoachProvider()
