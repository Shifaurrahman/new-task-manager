import json
import re

import requests

from app.config import settings


class HermesError(Exception):
    """Raised when the Hermes agent is unreachable or replies with nothing usable."""


def send_to_hermes(message: str, session_id: str | None = None, context: list[dict] | None = None) -> dict:
    """
    Sends the user's message to the Hermes Agent API server (started via
    `hermes` on this machine, exposed at HERMES_API_URL) and returns the
    parsed JSON the agent replied with.

    Hermes is loaded with a skill (SKILL.md) that instructs it to:
      1. Classify the message as SAVE_NOTE / QUESTION / CLARIFY
      2. If SAVE_NOTE: call POST /api/notes/direct-save on THIS backend
         itself (via its own exec/curl tool) to persist the note
      3. If QUESTION: answer using the `context` passed in below (already
         injected into the prompt) — no tool call needed
      4. Reply with ONLY this JSON shape:
         {"intent": "SAVE_NOTE|QUESTION|CLARIFY", "message": "...",
          "category": "work|personal|general", "topic": "..."}

    `context`, if provided, is a list of dicts like
    {"category": ..., "topic": ..., "content": ...} — the caller (chat.py)
    fetches these from the DB before calling this function, so Hermes
    doesn't need to curl /api/notes/context itself.
    """
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.HERMES_API_KEY}",
    }
    if session_id:
        # Keeps each browser user's conversation isolated on the Hermes side.
        headers["X-Hermes-Session-Id"] = session_id

    context_block = ""
    if context:
        lines = "\n".join(
            f"- [{n['category']}/{n['topic']}] {n['content']}" for n in context
        )
        context_block = f"\n\nSaved notes (use these to answer if relevant):\n{lines}"
    elif context is not None:
        context_block = "\n\nSaved notes: (none yet)"

    payload = {
        "model": settings.HERMES_MODEL,
        "messages": [
            {
                "role": "user",
                # Force-load the skill every turn via its slash command.
                # Without this, Hermes sometimes replies conversationally
                # and skips the skill + JSON format entirely, since a
                # custom skill isn't always auto-matched the way a
                # well-known bundled skill would be.
                "content": f"/new-task-manager {message}{context_block}",
            }
        ],
    }

    try:
        # 120s was too tight — invoking the skill (which runs a terminal/curl
        # tool call internally for SAVE_NOTE) plus a free-tier model's
        # latency can exceed it, causing a false-negative timeout even
        # though Hermes eventually replies correctly. 240s gives headroom.
        resp = requests.post(settings.HERMES_API_URL, headers=headers, json=payload, timeout=240)
        resp.raise_for_status()
    except requests.RequestException as e:
        raise HermesError(f"Could not reach Hermes agent at {settings.HERMES_API_URL}: {e}") from e

    data = resp.json()
    try:
        raw_content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as e:
        raise HermesError(f"Unexpected Hermes response shape: {data}") from e

    cleaned = raw_content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:]
        cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Fallback 1: the model sometimes wraps the JSON in extra prose
    # ("Sure! Here's the note: {...}"). Pull out the first {...} block
    # that looks like our expected shape and try to parse just that.
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    # Fallback 2: the model answered in plain prose / markdown instead of
    # JSON entirely (most common on longer, multi-point QUESTION answers,
    # where the model "forgets" the JSON envelope). Rather than 502 the
    # whole request and throw away a perfectly good answer, wrap the raw
    # text as a QUESTION reply so the user still sees it.
    print(f"[HERMES RAW REPLY - NOT JSON, WRAPPING AS FALLBACK]\n{raw_content}\n")
    if raw_content.strip():
        return {
            "intent": "QUESTION",
            "message": raw_content.strip(),
            "category": "general",
            "topic": "",
        }

    raise HermesError("Hermes returned an empty reply.")