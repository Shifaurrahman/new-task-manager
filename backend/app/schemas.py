from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


# ---------- React-facing (chat) ----------

class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    role: str
    content: str
    message_type: str                  # "note" | "answer" | "clarify"
    category: Optional[str] = None
    topic: Optional[str] = None


class ChatMessageOut(BaseModel):
    id: int
    role: str
    content: str
    message_type: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Hermes-facing (notes) ----------

class NoteCreate(BaseModel):
    content: str
    category: Optional[str] = "general"
    topic: Optional[str] = ""
    source_message_id: Optional[int] = None


class NoteOut(BaseModel):
    id: int
    content: str
    category: str
    topic: str
    created_at: datetime

    class Config:
        from_attributes = True