"""Seed the DB with the user's current Google ADK learning journey.

Chapter numbers/titles/percents mirror the roadmap tracked in
learning/adk-agent/NOTES.md as of 2026-07-01. Idempotent — skips if the
"Google ADK" subject already exists.

Run with `make seed` (see backend/Makefile target) or directly:
    uv run python -m app.seed
"""

from sqlmodel import Session, select

from .db import engine, init_db
from .models import Chapter, Subject

ADK_CHAPTERS = [
    (1, "Foundations", "Agent, model (LiteLLM/Claude), Runner/event loop, CLI, Docker.", 100),
    (2, "Tool ecosystem", "Function tools, MCP (client+server, stdio+streamable-http), built-in tools, OpenAPI tools, long-running/HITL tools, tool auth.", 35),
    (3, "Multi-agent orchestration", "Static A2A delegation done; workflow agents (Sequential/Parallel/Loop), dynamic transfer_to_agent, agent-as-tool still open.", 20),
    (4, "State, memory, context", "Session state scoping, output_key chaining, persistent SessionService backends, MemoryService/RAG.", 0),
    (5, "Control & safety", "Before/after agent/model/tool callbacks, guardrails, planners.", 0),
    (6, "Evaluation", "adk eval, eval sets, trajectory scoring.", 0),
    (7, "Production deployment", "Cloud Run, Vertex AI Agent Engine, scaling, prod auth/secrets.", 0),
    (8, "Advanced protocols", "A2A auth/streaming, live bidi audio/video.", 0),
]


def seed() -> None:
    init_db()
    with Session(engine) as session:
        existing = session.exec(select(Subject).where(Subject.name == "Google ADK")).first()
        if existing:
            print("Google ADK subject already seeded, skipping.")
            return

        subject = Subject(
            name="Google ADK",
            description="Learning Google's Agent Development Kit, building learning/adk-agent hands-on.",
        )
        session.add(subject)
        session.commit()
        session.refresh(subject)

        for number, title, description, percent in ADK_CHAPTERS:
            session.add(
                Chapter(
                    subject_id=subject.id,
                    number=number,
                    title=title,
                    description=description,
                    percent=percent,
                )
            )
        session.commit()
        print(f"Seeded 'Google ADK' (id={subject.id}) with {len(ADK_CHAPTERS)} chapters.")


if __name__ == "__main__":
    seed()
