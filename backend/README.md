# New Task Manager — Backend

A single-user chatbot backend. The user types anything — a quote, a work
note, a personal thought, or a question about something saved earlier — and
the **Hermes Agent** decides what to do with it. This FastAPI service does
not classify or answer anything itself; it just:

1. Exposes `/chat/*` for the React frontend
2. Exposes `/api/notes/*` for **Hermes itself** to call back into (via its
   `exec`/curl tool) to save notes or fetch context
3. Stores everything in a database

## Architecture

```
React (Vite, :5173)
   │  POST /chat/message
   ▼
FastAPI (:8000)
   │  forwards message to Hermes
   ▼
Hermes Agent API server (:8642)
   │  Hermes classifies + (if saving) curls back:
   ▼
FastAPI (:8000) /api/notes/direct-save or /api/notes/context
   │
   ▼
Database (SQLite by default)
```

Hermes replies to FastAPI with strict JSON:
```json
{"intent": "SAVE_NOTE|QUESTION|CLARIFY", "message": "...", "category": "work|personal|general", "topic": "..."}
```
FastAPI logs that reply and returns it to React. It does not re-save the
note itself — Hermes already did that via `/api/notes/direct-save`.

## Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
copy .env.example .env       # Windows: copy | macOS/Linux: cp
```

Edit `.env` and set `HERMES_API_KEY` to the key shown in
`C:\Users\<you>\AppData\Local\hermes\.env` (or wherever your Hermes install
lives) under `API_SERVER_KEY`.

Make sure Hermes is running separately (`hermes` in its own terminal, with
the API server enabled) before starting this backend.

Run:
```bash
uvicorn app.main:app --reload --port 8000
```

Check it's up:
```bash
curl http://127.0.0.1:8000/
```

## Endpoints

| Method | Path | Called by | Purpose |
|---|---|---|---|
| POST | `/chat/message` | React | Send a user message, get the agent's reply |
| GET  | `/chat/history` | React | Full chat log |
| POST | `/api/notes/direct-save` | Hermes (internal) | Persist a note |
| GET  | `/api/notes/context` | Hermes (internal) | Fetch stored notes as JSON |

## Not included yet (by design, for now)

- OKF markdown formatting of notes (was removed — plain JSON context for
  now, can be layered back in later once the base flow is verified)
- Multi-user auth (this is a single-user personal tool)

## Still to update on the Hermes side

The Hermes skill file (`SKILL.md` / `AGENTS.md`) needs its Base URL and
endpoint paths corrected to match these routes:

```
Base URL: http://127.0.0.1:8000
POST {base_url}/api/notes/direct-save
GET  {base_url}/api/notes/context
```

And its response contract must match what `hermes_client.py` expects:
```json
{"intent": "SAVE_NOTE|QUESTION|CLARIFY", "message": "...", "category": "...", "topic": "..."}
```