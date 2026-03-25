"""
Family Table — FastAPI meal planner backend (Postgres edition)
Local dev:  DATABASE_URL=postgresql://user:pass@localhost/family_table uvicorn main:app --reload
Render:     DATABASE_URL is auto-injected from the linked Postgres service
"""

import json
import os
import uuid
from contextlib import contextmanager
from pathlib import Path

import psycopg2
import psycopg2.extras
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# ── App setup ──────────────────────────────────────────────────────────
app = FastAPI(title="Family Table", version="1.0.0")
STATIC_DIR = Path("static")

# ── Database ───────────────────────────────────────────────────────────
DATABASE_URL = os.environ["DATABASE_URL"]

# Render gives postgres:// but psycopg2 needs postgresql://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)


@contextmanager
def get_db():
    conn = psycopg2.connect(DATABASE_URL, cursor_factory=psycopg2.extras.RealDictCursor)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS weeks (
                    week_key   TEXT PRIMARY KEY,
                    data       JSONB NOT NULL,
                    updated_at TIMESTAMPTZ DEFAULT NOW()
                );

                CREATE TABLE IF NOT EXISTS library (
                    id         TEXT PRIMARY KEY,
                    name       TEXT NOT NULL,
                    category   TEXT NOT NULL DEFAULT 'any',
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)


init_db()

# ── Helpers ────────────────────────────────────────────────────────────
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def empty_week() -> dict:
    return {day: {"breakfast": "", "lunch": "", "dinner": ""} for day in DAYS}


# ── Models ─────────────────────────────────────────────────────────────
class WeekData(BaseModel):
    data: dict


class LibraryItem(BaseModel):
    name: str
    category: str = "any"


# ── Routes: Weeks ──────────────────────────────────────────────────────
@app.get("/api/weeks")
def list_weeks():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT week_key FROM weeks ORDER BY week_key ASC")
            rows = cur.fetchall()
    return {"weeks": [r["week_key"] for r in rows]}


@app.get("/api/week/{week_key}")
def get_week(week_key: str):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT data FROM weeks WHERE week_key = %s", (week_key,))
            row = cur.fetchone()
    if row:
        return {"week_key": week_key, "data": row["data"]}
    return {"week_key": week_key, "data": empty_week()}


@app.put("/api/week/{week_key}")
def save_week(week_key: str, body: WeekData):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO weeks (week_key, data, updated_at)
                VALUES (%s, %s::jsonb, NOW())
                ON CONFLICT (week_key) DO UPDATE
                    SET data = EXCLUDED.data,
                        updated_at = NOW()
            """, (week_key, json.dumps(body.data)))
    return {"ok": True, "week_key": week_key}


@app.delete("/api/week/{week_key}")
def delete_week(week_key: str):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM weeks WHERE week_key = %s", (week_key,))
    return {"ok": True}


# ── Routes: Library ────────────────────────────────────────────────────
@app.get("/api/library")
def get_library():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM library ORDER BY name ASC")
            rows = cur.fetchall()
    return {"library": [dict(r) for r in rows]}


@app.post("/api/library", status_code=201)
def add_meal(item: LibraryItem):
    if not item.name.strip():
        raise HTTPException(400, "Meal name cannot be empty")
    meal_id = str(uuid.uuid4())
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO library (id, name, category) VALUES (%s, %s, %s)",
                (meal_id, item.name.strip(), item.category),
            )
    return {"ok": True, "id": meal_id}


@app.delete("/api/library/{meal_id}")
def delete_meal(meal_id: str):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM library WHERE id = %s", (meal_id,))
    return {"ok": True}


# ── Health check ───────────────────────────────────────────────────────
@app.get("/api/health")
def health():
    return {"status": "ok", "app": "Family Table"}


# ── Serve frontend ─────────────────────────────────────────────────────
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/{full_path:path}")
def serve_spa(full_path: str):
    return FileResponse(STATIC_DIR / "index.html")
