from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.config import get_settings
from app.models.user import User
from app.schemas.assistant import ChatRequest
from app.services.assistant_service import build_messages
from app.services.ollama_client import OllamaUnavailableError, stream_chat

router = APIRouter(prefix="/api/assistant", tags=["assistant"])
settings = get_settings()


async def _generate(db: Session, data: ChatRequest) -> AsyncIterator[str]:
    messages = build_messages(
        db, data.message, [h.model_dump() for h in data.history]
    )
    try:
        async for chunk in stream_chat(messages):
            yield chunk
    except OllamaUnavailableError:
        yield (
            "I can't reach the local AI model right now. Make sure Ollama is "
            f"running (`ollama serve`) with the `{settings.ollama_model}` model "
            "pulled (`ollama pull " + settings.ollama_model + "`), then try again."
        )


@router.post("/chat")
def chat(
    data: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return StreamingResponse(_generate(db, data), media_type="text/plain")
