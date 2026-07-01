# learning-tracker

A companion app tracking everything I'm learning: **subjects** (e.g. "Google
ADK"), each broken into **chapters** with a 0–100% progress value. Built to be
called from other apps — the habits-tracker app polls it to award XP for
learning progress, the same pattern as gym-tracker's separate RPG game reading
its Airtable completions table.

- **Backend**: FastAPI + SQLite (via SQLModel), no auth — trusted local
  network only (see [Auth](#auth) below).
- **Frontend**: Next.js + Tailwind, dark theme matching gym-tracker's palette.

## Run it

```bash
make install    # uv sync (backend) + npm install (frontend)
make seed       # populate "Google ADK" with its current 8-chapter roadmap
make dev        # backend on :19000, frontend on :19001
```

Or separately: `make api` / `make web`. API docs (interactive, useful for
wiring up another app) are at http://localhost:19000/docs.

## Data model

```
Subject                    Chapter                     Event
├── id                     ├── id                      ├── id
├── name                   ├── subject_id               ├── subject_id
├── description            ├── number                   ├── chapter_id
└── created_at             ├── title                     ├── old_percent
                            ├── description               ├── new_percent
                            ├── percent (0-100) ◄─ source  ├── xp_awarded
                            │   of truth; status is       └── created_at
                            │   derived, never stored
                            └── updated_at
```

`percent` is the only thing you ever write to a chapter. `status`
(`not_started` / `in_progress` / `done`) is computed from it on every read, so
it can't drift out of sync. Every time a chapter's `percent` changes, an
append-only `Event` row is written — that's the feed the habits app polls.

## API for the habits app

The endpoints below are the integration surface. Everything else (creating
subjects/chapters, editing titles) is for the frontend.

### `GET /progress/summary`

One-shot snapshot — good for a dashboard widget in the habits app.

```json
{
  "subjects_count": 1,
  "chapters_total": 8,
  "chapters_done": 1,
  "overall_percent": 20.6,
  "total_xp": 10
}
```

### `GET /events?since=<ISO timestamp>&limit=100`

**This is the one to poll.** Pass the `created_at` of the last event you saw;
get back only what's new, oldest first. Award `xp_awarded` for each event and
you'll never double-count, even across restarts — just persist the last
`created_at` you processed.

```bash
curl "http://localhost:19000/events?since=2026-07-01T00:00:00"
```

```json
[
  {
    "id": 1,
    "subject_id": 1,
    "subject_name": "Google ADK",
    "chapter_id": 2,
    "chapter_title": "Tool ecosystem",
    "old_percent": 35,
    "new_percent": 45,
    "xp_awarded": 10,
    "created_at": "2026-07-01T18:54:49.473352"
  }
]
```

`xp_awarded` is `max(0, new_percent - old_percent)` — 1 XP per percentage
point of forward progress. Correcting a percent downward (you overestimated
earlier) writes an event but awards 0 XP, it never claws back XP already
granted.

### `PATCH /chapters/{id}`

If the habits app (or a Claude session) is the thing recording progress, this
is what it calls: `{"percent": 45}`. This is what generates the `Event` row
above.

## Auth

None. CORS is wide open too. This only ever runs on the local network for
personal use — if that changes, add an API key header before exposing it
anywhere else.

## Ports

Both in the 19000s to avoid clashing with other local services:
`BACKEND_PORT=19000`, `FRONTEND_PORT=19001` (override via `make dev
BACKEND_PORT=... FRONTEND_PORT=...`).
