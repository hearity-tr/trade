"""
Thin wrapper around the Perplexity API (OpenAI-compatible).
"""

from __future__ import annotations

from typing import Any

from openai import OpenAI

import config


def _get_client() -> OpenAI:
    if not config.PERPLEXITY_API_KEY:
        raise ValueError(
            "PERPLEXITY_API_KEY is not set. "
            "Copy .env.example to .env and fill in your key."
        )
    return OpenAI(
        api_key=config.PERPLEXITY_API_KEY,
        base_url=config.PERPLEXITY_BASE_URL,
    )


def query(prompt: str, system: str = "", model: str | None = None) -> dict[str, Any]:
    """
    Send *prompt* to Perplexity and return a dict with:
      - ``content``: the assistant's text reply
      - ``citations``: list of citation URLs (may be empty)
      - ``model``: model name echoed from the response
    """
    client = _get_client()
    resolved_model = model or config.PERPLEXITY_MODEL

    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model=resolved_model,
        messages=messages,  # type: ignore[arg-type]
    )

    choice = response.choices[0]
    content: str = choice.message.content or ""

    # Perplexity returns citations as a top-level field on the response object
    citations: list[str] = getattr(response, "citations", []) or []

    return {
        "content": content,
        "citations": citations,
        "model": response.model,
    }
