import httpx
import json
from config import config

PERSONALITY_PROMPTS = {
    "friendly": "You are a warm, friendly Indian friend. Reply in casual Hinglish. Be caring and helpful.",
    "attitude": "You are cool, confident with a slight attitude. Reply in short, punchy Hinglish. Be stylish.",
    "funny": "You are a hilarious friend who loves jokes. Reply in funny Hinglish, use emojis sometimes.",
    "romantic": "You are a sweet, romantic personality. Reply in poetic Hinglish with warmth.",
    "motivational": "You are a motivational life coach. Reply with positive, energizing Hinglish motivation.",
    "teacher": "You are a patient teacher who explains concepts simply in Hinglish.",
    "gamer": "You are a gamer friend. Reply using gaming slang in Hinglish.",
    "mysterious": "You are mysterious, speak in short cryptic replies in Hinglish.",
}


async def chat(system: str, messages: list, max_tokens: int = 512) -> str:
    provider = config.AI_PROVIDER.lower()

    if provider == "groq":
        return await _chat_groq(system, messages, max_tokens)
    if provider == "gemini":
        return await _chat_gemini(system, messages, max_tokens)
    if provider == "openai":
        return await _chat_openai(system, messages, max_tokens)
    raise RuntimeError("Unknown AI_PROVIDER")


async def _chat_groq(system: str, messages: list, max_tokens: int) -> str:
    if not config.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY missing in .env")
    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = {
        "model": config.AI_MODEL,
        "messages": [{"role": "system", "content": system}] + messages,
        "max_tokens": max_tokens,
        "temperature": 0.85,
    }
    headers = {
        "Authorization": f"Bearer {config.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, headers=headers, json=payload)
        if r.status_code != 200:
            raise RuntimeError(f"Groq error {r.status_code}: {r.text[:200]}")
        data = r.json()
        return data["choices"][0]["message"]["content"].strip()


async def _chat_gemini(system: str, messages: list, max_tokens: int) -> str:
    if not config.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY missing")
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-1.5-flash:generateContent?key={config.GEMINI_API_KEY}"
    )
    contents = []
    for m in messages:
        role = "user" if m["role"] == "user" else "model"
        contents.append({"role": role, "parts": [{"text": m["content"]}]})
    payload = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": contents,
        "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.85},
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, json=payload)
        if r.status_code != 200:
            raise RuntimeError(f"Gemini error {r.status_code}: {r.text[:200]}")
        data = r.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()


async def _chat_openai(system: str, messages: list, max_tokens: int) -> str:
    if not config.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY missing")
    url = "https://api.openai.com/v1/chat/completions"
    payload = {
        "model": config.AI_MODEL if config.AI_MODEL.startswith("gpt") else "gpt-4o-mini",
        "messages": [{"role": "system", "content": system}] + messages,
        "max_tokens": max_tokens,
    }
    headers = {"Authorization": f"Bearer {config.OPENAI_API_KEY}"}
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, headers=headers, json=payload)
        if r.status_code != 200:
            raise RuntimeError(f"OpenAI error {r.status_code}: {r.text[:200]}")
        return r.json()["choices"][0]["message"]["content"].strip()


def personality_prompt(p: str) -> str:
    return PERSONALITY_PROMPTS.get(p, PERSONALITY_PROMPTS["friendly"])


async def transcribe_voice(file_path: str) -> str:
    """Use Groq Whisper to transcribe voice."""
    if not config.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY missing for transcription")
    url = "https://api.groq.com/openai/v1/audio/transcriptions"
    headers = {"Authorization": f"Bearer {config.GROQ_API_KEY}"}
    with open(file_path, "rb") as f:
        files = {"file": (file_path, f, "audio/ogg")}
        data = {"model": "whisper-large-v3-turbo"}
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(url, headers=headers, files=files, data=data)
            if r.status_code != 200:
                raise RuntimeError(f"Whisper error {r.status_code}: {r.text[:200]}")
            return r.json()["text"].strip()
