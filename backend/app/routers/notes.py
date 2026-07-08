from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import NoteCreate, NoteOut
from app import crud

# NOTE: These routes are not called by the React frontend. They are called
# by the Hermes Agent itself (via its exec/curl tool, per the skill file
# loaded on the Hermes side) to persist notes and fetch context.
router = APIRouter(prefix="/api/notes", tags=["notes (called by Hermes)"])


@router.post("/direct-save", response_model=NoteOut)
def direct_save(payload: NoteCreate, db: Session = Depends(get_db)):
    note = crud.create_note(
        db,
        content=payload.content,
        category=payload.category or "general",
        topic=payload.topic or "",
        confidence=1.0,
        source_message_id=payload.source_message_id,
    )
    return note


@router.get("/context")
def get_context(db: Session = Depends(get_db)):
    """
    Returns stored notes as a plain JSON array (no OKF/markdown formatting
    for now — that can be layered back in later once the basic flow works).
    """
    notes = crud.get_notes(db, limit=30)
    return {
        "notes": [
            {
                "id": n.id,
                "content": n.content,
                "category": n.category,
                "topic": n.topic,
                "created_at": n.created_at.isoformat(),
            }
            for n in notes
        ]
    }