from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(String(20), nullable=False)          # "user" | "assistant"
    content = Column(Text, nullable=False)
    message_type = Column(String(20), nullable=True)   # "note" | "answer" | "clarify"
    created_at = Column(DateTime, default=datetime.utcnow)

    notes = relationship("Note", back_populates="source_message")


class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    category = Column(String(20), default="general")   # "work" | "personal" | "general"
    topic = Column(String(100), default="")             # short tag, e.g. "client meeting"
    confidence = Column(Float, default=1.0)
    source_message_id = Column(Integer, ForeignKey("chat_messages.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    source_message = relationship("ChatMessage", back_populates="notes")