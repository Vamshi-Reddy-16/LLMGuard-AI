"""Persisted, immutable policy versions around the deterministic policy engine."""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any

from .policy import PROFILES, evaluate_profile, validate_policy

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

def ensure(conn: sqlite3.Connection) -> None:
    conn.execute("CREATE TABLE IF NOT EXISTS policy_versions (version_id TEXT PRIMARY KEY, project_id TEXT NOT NULL, policy_id TEXT NOT NULL, version_number INTEGER NOT NULL, status TEXT NOT NULL, config TEXT NOT NULL, created_at TEXT NOT NULL, published_at TEXT, UNIQUE(project_id, policy_id, version_number))")
    project = conn.execute("SELECT project_id FROM projects ORDER BY created_at LIMIT 1").fetchone()
    if project and not conn.execute("SELECT 1 FROM policy_versions LIMIT 1").fetchone():
        for policy_id, config in PROFILES.items():
            stamp = now(); conn.execute("INSERT INTO policy_versions VALUES(?,?,?,?,?,?,?,?)", (str(uuid.uuid4()), project[0], policy_id, 1, "published", json.dumps(config, sort_keys=True), stamp, stamp))

def list_versions(conn: sqlite3.Connection, project_id: str, policy_id: str | None = None) -> list[dict[str, Any]]:
    query = "SELECT version_id,project_id,policy_id,version_number,status,config,created_at,published_at FROM policy_versions WHERE project_id=?"
    args: list[Any] = [project_id]
    if policy_id: query += " AND policy_id=?"; args.append(policy_id)
    query += " ORDER BY policy_id,version_number DESC"
    return [_item(row) for row in conn.execute(query, args).fetchall()]

def _item(row) -> dict[str, Any]:
    return {"version_id": row[0], "project_id": row[1], "policy_id": row[2], "version": row[3], "status": row[4], "config": json.loads(row[5]), "created_at": row[6], "published_at": row[7]}

def create_draft(conn: sqlite3.Connection, project_id: str, policy_id: str, config: dict[str, Any]) -> dict[str, Any]:
    validate_policy(config)
    row = conn.execute("SELECT COALESCE(MAX(version_number),0) FROM policy_versions WHERE project_id=? AND policy_id=?", (project_id, policy_id)).fetchone()
    version = int(row[0]) + 1
    stamp = now(); vid = str(uuid.uuid4())
    conn.execute("INSERT INTO policy_versions VALUES(?,?,?,?,?,?,?,?)", (vid, project_id, policy_id, version, "draft", json.dumps(config, sort_keys=True), stamp, None))
    return _item((vid, project_id, policy_id, version, "draft", json.dumps(config), stamp, None))

def publish(conn: sqlite3.Connection, version_id: str) -> dict[str, Any]:
    row = conn.execute("SELECT version_id,project_id,policy_id,version_number,status,config,created_at,published_at FROM policy_versions WHERE version_id=?", (version_id,)).fetchone()
    if not row: raise KeyError("policy version not found")
    if row[4] != "draft": raise ValueError("only draft policies can be published; published versions are immutable")
    stamp = now(); conn.execute("UPDATE policy_versions SET status='published',published_at=? WHERE version_id=? AND status='draft'", (stamp, version_id)); conn.commit()
    return _item((row[0], row[1], row[2], row[3], "published", row[5], row[6], stamp))

def simulate(conn: sqlite3.Connection, version_id: str, assessments: list[dict[str, Any]], source: str = "prompt") -> dict[str, Any]:
    row = conn.execute("SELECT version_id,project_id,policy_id,version_number,status,config,created_at,published_at FROM policy_versions WHERE version_id=?", (version_id,)).fetchone()
    if not row: raise KeyError("policy version not found")
    config = json.loads(row[5]); results=[]
    for assessment in assessments:
        results.append(evaluate_profile(row[2], config, assessment, source))
    return {"version": _item(row), "count": len(results), "results": results, "mutated_live_policy": False}
