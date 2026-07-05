"""Standalone entrypoint used only by the Playwright E2E suite.

Spins up a throwaway SQLite DB, migrates it, seeds sample data, then serves
the API — so `pnpm test` in frontend/e2e can drive real HTTP traffic against
a known-good dataset without touching whatever DATABASE_URL is configured
for normal dev use.

Lives at the backend root (not inside app/) so this script's own directory
is on sys.path, making `app.main` importable when uvicorn.run() loads it.
"""

import os
import subprocess
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
DB_PATH = BACKEND_DIR / "e2e_test.db"
MEDIA_DIR = BACKEND_DIR / "media_e2e"

os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{DB_PATH.as_posix()}"
os.environ["MEDIA_LOCAL_DIR"] = str(MEDIA_DIR)

if DB_PATH.exists():
    DB_PATH.unlink()

subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True, cwd=BACKEND_DIR)
subprocess.run([sys.executable, "-m", "app.seed.seed"], check=True, cwd=BACKEND_DIR)

import uvicorn  # noqa: E402

# Port 8000 matches both apps' vite.config.ts dev proxy — keeps the E2E setup
# from needing a separate proxy target just for tests.
uvicorn.run("app.main:app", host="127.0.0.1", port=8000)
