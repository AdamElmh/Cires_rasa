from typing import Optional

from fastapi import APIRouter
import httpx
from pydantic import BaseModel

router = APIRouter(tags=["Chat"])

RASA_REST_URL = "http://127.0.0.1:5005/webhooks/rest/webhook"  # change if needed


class ChatIn(BaseModel):
    message: str
    sender: Optional[str] = "admin-ui"


@router.post("/chat")
async def chat_proxy(payload: ChatIn):
    async with httpx.AsyncClient(timeout=15.0) as client:
        r = await client.post(
            RASA_REST_URL,
            json={"sender": payload.sender or "admin-ui", "message": payload.message},
        )
        r.raise_for_status()
        return r.json()
