import json
from collections.abc import AsyncIterator

import httpx

from app.core.config import get_settings

settings = get_settings()


class OllamaUnavailableError(Exception):
    pass


async def stream_chat(messages: list[dict[str, str]]) -> AsyncIterator[str]:
    """Streams response text chunks from a local Ollama instance.

    Raises OllamaUnavailableError if Ollama isn't reachable, so the caller
    can degrade gracefully instead of surfacing a raw connection error.
    """
    payload = {"model": settings.ollama_model, "messages": messages, "stream": True}

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream(
                "POST", f"{settings.ollama_base_url}/api/chat", json=payload
            ) as response:
                if response.status_code != 200:
                    raise OllamaUnavailableError(
                        f"Ollama returned status {response.status_code}"
                    )
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    chunk = json.loads(line)
                    content = chunk.get("message", {}).get("content", "")
                    if content:
                        yield content
                    if chunk.get("done"):
                        break
    except httpx.ConnectError as exc:
        raise OllamaUnavailableError("Could not connect to Ollama") from exc
    except httpx.TimeoutException as exc:
        raise OllamaUnavailableError("Ollama request timed out") from exc
