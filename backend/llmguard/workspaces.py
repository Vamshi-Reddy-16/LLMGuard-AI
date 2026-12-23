"""Local developer projects and hashed gateway credentials."""
from __future__ import annotations

import hashlib
import secrets
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any

SCOPES = {"analyze:prompt", "analyze:document", "analyze:context", "analyze:batch", "read:results", "read:models"}

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

def ensure(conn: sqlite3.Connection) -> None:
    conn.execute("CREATE TABLE IF NOT EXISTS workspaces (workspace_id TEXT PRIMARY KEY, name TEXT NOT NULL, created_at TEXT NOT NULL)")
    conn.execute("CREATE TABLE IF NOT EXISTS projects (project_id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL, name TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', category TEXT NOT NULL, default_policy TEXT NOT NULL, detector_config TEXT NOT NULL, provider_config TEXT NOT NULL, retention_config TEXT NOT NULL, review_config TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)")
    conn.execute("CREATE TABLE IF NOT EXISTS project_api_keys (key_id TEXT PRIMARY KEY, project_id TEXT NOT NULL, name TEXT NOT NULL, key_prefix TEXT NOT NULL, key_hash TEXT NOT NULL UNIQUE, scopes TEXT NOT NULL, expires_at TEXT, revoked_at TEXT, created_at TEXT NOT NULL, last_used_at TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS usage_events (event_id TEXT PRIMARY KEY, project_id TEXT NOT NULL, route TEXT NOT NULL, status TEXT NOT NULL, latency_ms REAL NOT NULL, input_chars INTEGER NOT NULL, created_at TEXT NOT NULL)")
    columns = {row[1] for row in conn.execute("PRAGMA table_info(scans)")}
    if "project_id" not in columns:
        conn.execute("ALTER TABLE scans ADD COLUMN project_id TEXT")
    if not conn.execute("SELECT 1 FROM workspaces LIMIT 1").fetchone():
        wid, pid, stamp = str(uuid.uuid4()), str(uuid.uuid4()), now()
        conn.execute("INSERT INTO workspaces VALUES(?,?,?)", (wid, "Local workspace", stamp))
        conn.execute("INSERT INTO projects VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (pid, wid, "Default project", "Backward-compatible local project", "general_assistant", "general_assistant", "{}", "{}", "{}", "{}", 1, stamp, stamp))
        conn.execute("UPDATE scans SET project_id=? WHERE project_id IS NULL", (pid,))

def default_project(conn: sqlite3.Connection) -> str:
    row = conn.execute("SELECT project_id FROM projects WHERE active=1 ORDER BY created_at LIMIT 1").fetchone()
    if not row: raise ValueError("no active project exists")
    return row[0]

def project(conn: sqlite3.Connection, project_id: str) -> dict[str, Any] | None:
    row = conn.execute("SELECT project_id,workspace_id,name,description,category,default_policy,detector_config,provider_config,retention_config,review_config,active,created_at,updated_at FROM projects WHERE project_id=?", (project_id,)).fetchone()
    if not row: return None
    keys = ("project_id", "workspace_id", "name", "description", "category", "default_policy", "detector_config", "provider_config", "retention_config", "review_config", "active", "created_at", "updated_at")
    item = dict(zip(keys, row)); item["active"] = bool(item["active"]); return item

def list_projects(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    return [project(conn, row[0]) for row in conn.execute("SELECT project_id FROM projects ORDER BY created_at")]

def create_project(conn: sqlite3.Connection, name: str, description: str, category: str, policy: str) -> dict[str, Any]:
    if not name.strip() or len(name) > 120: raise ValueError("project name must be 1-120 characters")
    workspace = conn.execute("SELECT workspace_id FROM workspaces ORDER BY created_at LIMIT 1").fetchone()
    if not workspace: raise ValueError("workspace is not initialized")
    pid, stamp = str(uuid.uuid4()), now()
    conn.execute("INSERT INTO projects VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (pid, workspace[0], name.strip(), description[:500], category[:80], policy, "{}", "{}", "{}", "{}", 1, stamp, stamp))
    return project(conn, pid)

def _hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def create_key(conn: sqlite3.Connection, project_id: str, name: str, scopes: list[str], expires_at: str | None) -> tuple[dict[str, Any], str]:
    if not project(conn, project_id): raise KeyError("project not found")
    if not scopes or any(scope not in SCOPES for scope in scopes): raise ValueError("unsupported credential scope")
    token, kid, stamp = "lgk_" + secrets.token_urlsafe(32), str(uuid.uuid4()), now()
    scopes = sorted(set(scopes)); conn.execute("INSERT INTO project_api_keys VALUES(?,?,?,?,?,?,?,?,?,?)", (kid, project_id, name[:120], token[:12], _hash(token), ",".join(scopes), expires_at, None, stamp, None))
    return {"key_id": kid, "project_id": project_id, "name": name[:120], "key_prefix": token[:12], "scopes": scopes, "expires_at": expires_at, "created_at": stamp, "last_used_at": None, "revoked": False}, token

def list_keys(conn: sqlite3.Connection, project_id: str) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT key_id,project_id,name,key_prefix,scopes,expires_at,revoked_at,created_at,last_used_at FROM project_api_keys WHERE project_id=? ORDER BY created_at DESC", (project_id,)).fetchall()
    return [{"key_id": r[0], "project_id": r[1], "name": r[2], "key_prefix": r[3], "scopes": r[4].split(","), "expires_at": r[5], "revoked": bool(r[6]), "created_at": r[7], "last_used_at": r[8]} for r in rows]

def authenticate(conn: sqlite3.Connection, token: str) -> dict[str, Any] | None:
    if not token.startswith("lgk_"): return None
    row = conn.execute("SELECT key_id,project_id,scopes,expires_at,revoked_at FROM project_api_keys WHERE key_hash=?", (_hash(token),)).fetchone()
    if not row or row[4] or (row[3] and row[3] <= now()): return None
    conn.execute("UPDATE project_api_keys SET last_used_at=? WHERE key_id=?", (now(), row[0])); conn.commit()
    return {"key_id": row[0], "project_id": row[1], "scopes": set(row[2].split(","))}

def revoke(conn: sqlite3.Connection, key_id: str, project_id: str) -> bool:
    cur = conn.execute("UPDATE project_api_keys SET revoked_at=? WHERE key_id=? AND project_id=? AND revoked_at IS NULL", (now(), key_id, project_id)); conn.commit(); return cur.rowcount == 1
