"""
Serviço de IA — suporte a Gemini (principal), OpenAI (backup) e Claude (legado)
"""
from config import config
import json
import re


async def _chamar_gemini(prompt: str, max_tokens: int = 1500) -> str:
    import httpx
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{config.GEMINI_MODEL}:generateContent"
    headers = {"Content-Type": "application/json"}
    params  = {"key": config.GEMINI_API_KEY}
    body    = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.3},
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, headers=headers, params=params, json=body)
        r.raise_for_status()
    data = r.json()
    return data["candidates"][0]["content"]["parts"][0]["text"].strip()


async def _chamar_openai(prompt: str, max_tokens: int = 1500) -> str:
    import httpx
    url     = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {config.OPENAI_API_KEY}", "Content-Type": "application/json"}
    body    = {
        "model": config.OPENAI_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0.3,
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, headers=headers, json=body)
        r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


async def _chamar_claude(prompt: str, max_tokens: int = 1500) -> str:
    from anthropic import Anthropic
    client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
    msg = client.messages.create(
        model=config.CLAUDE_MODEL,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    return msg.content[0].text.strip()


async def chamar_ia(prompt: str, max_tokens: int = 1500) -> str:
    """
    Chama o provedor de IA configurado.
    Fallback automático: Gemini → OpenAI → Claude.
    """
    erros = []

    async def _tentar(nome, fn):
        try:
            return await fn(prompt, max_tokens)
        except Exception as e:
            erros.append(f"{nome}: {e}")
            return None

    if config.IA_PROVIDER == "gemini" and config.GEMINI_API_KEY:
        r = await _tentar("Gemini", _chamar_gemini)
        if r: return r

    if config.OPENAI_API_KEY:
        r = await _tentar("OpenAI", _chamar_openai)
        if r: return r

    if config.ANTHROPIC_API_KEY:
        r = await _tentar("Claude", _chamar_claude)
        if r: return r

    raise RuntimeError(f"Nenhum provedor de IA disponível. Erros: {'; '.join(erros)}")


def _extrair_json(texto: str) -> dict:
    """Extrai JSON de resposta de IA (tolera markdown fences)."""
    limpo = re.sub(r"```(?:json)?|```", "", texto).strip()
    return json.loads(limpo)
