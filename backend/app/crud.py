from sqlalchemy.orm import Session
from sqlalchemy import desc

from app import models


def create_chat_message(db: Session, role: str, content: str, message_type: str = None) -> models.ChatMessage:
    msg = models.ChatMessage(role=role, content=content, message_type=message_type)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def create_note(
    db: Session,
    content: str,
    category: str,
    topic: str,
    confidence: float,
    source_message_id: int = None,
) -> models.Note:
    note = models.Note(
        content=content,
        category=category,
        topic=topic,
        confidence=confidence,
        source_message_id=source_message_id,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def get_notes(db: Session, limit: int = 30):
    # No category filter here on purpose — the LLM (Hermes) judges relevance
    # itself using topic + content, since a personal knowledge base is small
    # enough to pass in full as context.
    return db.query(models.Note).order_by(desc(models.Note.created_at)).limit(limit).all()


def get_chat_history(db: Session, limit: int = 50):
    return (
        db.query(models.ChatMessage)
        .order_by(models.ChatMessage.created_at.asc())
        .limit(limit)
        .all()
    )