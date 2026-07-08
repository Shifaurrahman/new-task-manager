from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ChatRequest, ChatResponse, ChatMessageOut
from app.agent.hermes_client import send_to_hermes, HermesError
from app import crud

router = APIRouter(prefix="/chat", tags=["chat (called by React)"])

INTENT_TO_TYPE = {
    "SAVE_NOTE": "note",
    "QUESTION": "answer",
    "CLARIFY": "clarify",
}


@router.post("/message", response_model=ChatResponse)
def handle_message(payload: ChatRequest, db: Session = Depends(get_db)):
    user_msg = crud.create_chat_message(db, role="user", content=payload.message)

    # Fetch existing notes and pass as context — Hermes no longer needs to
    # curl /api/notes/context itself for QUESTION turns.
    notes = crud.get_notes(db, limit=30)
    context = [
        {"category": n.category, "topic": n.topic, "content": n.content}
        for n in notes
    ]

    try:
        result = send_to_hermes(
            payload.message,
            session_id=f"session-{user_msg.id}",
            context=context,
        )
    except HermesError as e:
        raise HTTPException(status_code=502, detail=str(e))

    intent = result.get("intent", "CLARIFY")
    reply_text = result.get("message", "Sorry, I didn't understand that.")
    category = result.get("category")
    topic = result.get("topic")
    message_type = INTENT_TO_TYPE.get(intent, "clarify")

    crud.create_chat_message(db, role="assistant", content=reply_text, message_type=message_type)

    return ChatResponse(
        role="assistant",
        content=reply_text,
        message_type=message_type,
        category=category,
        topic=topic,
    )


@router.get("/history", response_model=list[ChatMessageOut])
def get_history(db: Session = Depends(get_db)):
    return crud.get_chat_history(db)