"""FastAPI web application exposing the chatbot over HTTP.

Run locally with::

    uvicorn bot.app:app --reload

The app serves a small single-page web UI at ``/`` and a JSON API at
``/api/chat``. A health probe is available at ``/api/health``.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from bot import __version__
from bot.engine import ChatBot

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="bot", version=__version__)
bot = ChatBot()


class ChatRequest(BaseModel):
    message: str = Field(..., description="The user's message to the bot.")


class ChatResponse(BaseModel):
    reply: str
    intent: str


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    result = bot.reply(request.message)
    return ChatResponse(reply=result.text, intent=result.intent)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
