from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import chat, notes

# Creates task_manager.db and its tables on first run.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="New Task Manager API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)    # /chat/message, /chat/history      (React -> here)
app.include_router(notes.router)   # /api/notes/direct-save, /context  (Hermes -> here)


@app.get("/")
def root():
    return {"status": "ok", "service": "new-task-manager-backend"}