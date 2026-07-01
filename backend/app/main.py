"""FastAPI app entrypoint.

    uv run uvicorn app.main:app --reload --port 19000

Interactive API docs (useful when wiring up the habits app) are auto-served
at /docs.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import init_db
from .routers import chapters, events, progress, subjects

app = FastAPI(title="learning-tracker", version="0.1.0")

# No auth (see README) — CORS is wide open too, since this only ever runs on
# the local network for personal use.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(subjects.router)
app.include_router(chapters.router)
app.include_router(progress.router)
app.include_router(events.router)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}
