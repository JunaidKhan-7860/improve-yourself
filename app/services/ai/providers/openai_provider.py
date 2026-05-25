import json
import urllib.error
import urllib.request

from flask import current_app

from app.services.ai.providers.base import AIProvider


class OpenAIProvider(AIProvider):
    name = 'openai'

    def complete(self, system_prompt: str, messages: list[dict], max_tokens: int = 800) -> str:
        api_key = current_app.config.get('OPENAI_API_KEY')
        if not api_key:
            raise RuntimeError('OPENAI_API_KEY not configured')

        payload = {
            'model': current_app.config.get('OPENAI_MODEL', 'gpt-4o-mini'),
            'max_tokens': max_tokens,
            'messages': [{'role': 'system', 'content': system_prompt}, *messages],
        }
        req = urllib.request.Request(
            'https://api.openai.com/v1/chat/completions',
            data=json.dumps(payload).encode(),
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {api_key}',
            },
            method='POST',
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode())
            return data['choices'][0]['message']['content'].strip()
        except urllib.error.HTTPError as e:
            body = e.read().decode() if e.fp else str(e)
            raise RuntimeError(f'OpenAI API error: {body}') from e
