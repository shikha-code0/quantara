"""
Secure backend LLM provider wrapper for QUANTARA.

Design principle (honesty first):
- Reads API keys ONLY from backend `.env` via `app.config.settings`.
- Supports OpenAI or Google Gemini over standard HTTPS REST calls using `httpx`
  (no extra heavy SDK dependencies needed).
- When LLM_PROVIDER=none or no key is set, transparently reports
  `deterministic_engine` mode and uses rule-based planning/recovery reasoning.
"""

from typing import Optional
import httpx

from app.config import settings


def generate_reasoning_note(prompt: str, fallback_text: str) -> tuple[str, str]:
    """
    Generate an optional concise agent reasoning note via the configured LLM provider.
    Returns (text, mode_used). Falls back safely to `fallback_text` if disabled or unreachable.
    """
    mode = settings.active_execution_mode
    if mode == "deterministic_engine":
        return fallback_text, "deterministic_engine"

    try:
        if mode == "llm_openai":
            resp = httpx.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.OPENAI_MODEL,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are a concise AI evaluation agent inside QUANTARA. Respond in 1-2 factual sentences.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    "max_tokens": 120,
                    "temperature": 0.2,
                },
                timeout=8.0,
            )
            resp.raise_for_status()
            data = resp.json()
            text = data["choices"][0]["message"]["content"].strip()
            return text or fallback_text, "llm_openai"

        if mode == "llm_gemini":
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
            )
            resp = httpx.post(
                url,
                json={
                    "contents": [{"parts": [{"text": f"Respond in 1-2 factual sentences. {prompt}"}]}],
                    "generationConfig": {"maxOutputTokens": 120, "temperature": 0.2},
                },
                timeout=8.0,
            )
            resp.raise_for_status()
            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            return text or fallback_text, "llm_gemini"
    except Exception:
        # Never crash a simulation because of an external LLM outage; be honest about fallback
        return f"{fallback_text} (LLM fallback to deterministic policy.)", "deterministic_engine"

    return fallback_text, "deterministic_engine"
