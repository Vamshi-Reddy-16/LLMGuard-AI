"""Argon2id accounts, hashed server sessions, organizations and RBAC."""
from __future__ import annotations

import hashlib
import secrets
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

PASSWORD_HASHER = PasswordHasher()
SESSION_TTL_HOURS = 12
ROLES = {"owner", "admin", "developer", "analyst", "viewer"}
PERMISSIONS = {
    "owner": {"org:manage", "membership:manage", "project:create", "project:manage", "credential:manage", "policy:edit", "policy:publish", "scan:run", "scan:read", "review:decide", "analytics:read", "export:read"},
    "admin": {"membership:manage", "project:create", "project:manage", "credential:manage", "policy:edit", "policy:publish", "scan:run", "scan:read", "review:decide", "analytics:read", "export:read"},
    "developer": {"project:manage", "scan:run", "scan:read", "analytics:read"},
    "analyst": {"scan:read", "review:decide", "analytics:read", "export:read"},
    "viewer": {"scan:read", "analytics:read"},
}

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def ensure(conn: sqlite3.Connection) -> None:
    conn.execute("CREATE TABLE IF NOT EXISTS users (user_id TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE, display_name TEXT NOT NULL, password_hash TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL, last_authenticated_at TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS sessions (session_id TEXT PRIMARY KEY, user_id TEXT NOT NULL, token_hash TEXT NOT NULL UNIQUE, csrf_hash TEXT NOT NULL, created_at TEXT NOT NULL, expires_at TEXT NOT NULL, revoked_at TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS organizations (organization_id TEXT PRIMARY KEY, name TEXT NOT NULL, slug TEXT NOT NULL UNIQUE, status TEXT NOT NULL, created_at TEXT NOT NULL)")
    conn.execute("CREATE TABLE IF NOT EXISTS memberships (membership_id TEXT PRIMARY KEY, user_id TEXT NOT NULL, organization_id TEXT NOT NULL, role TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL, UNIQUE(user_id, organization_id))")
    conn.execute("CREATE TABLE IF NOT EXISTS invitations (invitation_id TEXT PRIMARY KEY, organization_id TEXT NOT NULL, email TEXT NOT NULL, role TEXT NOT NULL, token_hash TEXT NOT NULL UNIQUE, expires_at TEXT NOT NULL, invited_by TEXT NOT NULL, accepted_at TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS audit_events (event_id TEXT PRIMARY KEY, created_at TEXT NOT NULL, actor_user_id TEXT, organization_id TEXT, project_id TEXT, action TEXT NOT NULL, target_resource TEXT, outcome TEXT NOT NULL, request_id TEXT)")

def normalize_email(email: str) -> str:
    return email.strip().lower()

def validate_password(password: str) -> None:
    if not isinstance(password, str) or len(password) < 12 or len(password) > 256:
        raise ValueError("password must be between 12 and 256 characters")

def register(conn: sqlite3.Connection, email: str, display_name: str, password: str) -> dict[str, Any]:
    validate_password(password); email = normalize_email(email)
    if "@" not in email or not display_name.strip(): raise ValueError("valid email and display name are required")
    if conn.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone(): raise ValueError("account already exists")
    uid, stamp = str(uuid.uuid4()), now(); conn.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?)", (uid, email, display_name.strip()[:120], PASSWORD_HASHER.hash(password), "active", stamp, None))
    oid, slug = str(uuid.uuid4()), email.split("@")[0].replace(".", "-")[:40] + "-" + secrets.token_hex(3)
    conn.execute("INSERT INTO organizations VALUES(?,?,?,?,?)", (oid, display_name.strip()[:100] + "'s organization", slug, "active", stamp))
    conn.execute("INSERT INTO memberships VALUES(?,?,?,?,?,?)", (str(uuid.uuid4()), uid, oid, "owner", "active", stamp)); conn.commit()
    return {"user_id": uid, "email": email, "display_name": display_name.strip(), "organization_id": oid}

def login(conn: sqlite3.Connection, email: str, password: str) -> tuple[dict[str, Any], str, str]:
    user = conn.execute("SELECT user_id,email,display_name,password_hash,status FROM users WHERE email=?", (normalize_email(email),)).fetchone()
    try: valid = bool(user and user[4] == "active" and PASSWORD_HASHER.verify(user[3], password))
    except (VerifyMismatchError, InvalidHashError): valid = False
    if not valid: raise PermissionError("invalid email or password")
    if PASSWORD_HASHER.check_needs_rehash(user[3]): conn.execute("UPDATE users SET password_hash=? WHERE user_id=?", (PASSWORD_HASHER.hash(password), user[0]))
    stamp = now(); conn.execute("UPDATE users SET last_authenticated_at=? WHERE user_id=?", (stamp, user[0]))
    raw, csrf = secrets.token_urlsafe(48), secrets.token_urlsafe(32); expires = (datetime.now(timezone.utc) + timedelta(hours=SESSION_TTL_HOURS)).isoformat()
    conn.execute("INSERT INTO sessions VALUES(?,?,?,?,?,?,?)", (str(uuid.uuid4()), user[0], token_hash(raw), token_hash(csrf), stamp, expires, None)); conn.commit()
    return {"user_id": user[0], "email": user[1], "display_name": user[2]}, raw, csrf

def session(conn: sqlite3.Connection, raw: str) -> Optional[dict[str, Any]]:
    row = conn.execute("SELECT session_id,user_id,csrf_hash,expires_at FROM sessions WHERE token_hash=? AND revoked_at IS NULL", (token_hash(raw),)).fetchone()
    if not row or row[3] <= now(): return None
    user = conn.execute("SELECT user_id,email,display_name,status FROM users WHERE user_id=?", (row[1],)).fetchone()
    if not user or user[3] != "active": return None
    return {"session_id": row[0], "user_id": row[1], "csrf_hash": row[2], "user": {"user_id": user[0], "email": user[1], "display_name": user[2]}}

def revoke(conn: sqlite3.Connection, raw: str) -> None:
    conn.execute("UPDATE sessions SET revoked_at=? WHERE token_hash=?", (now(), token_hash(raw))); conn.commit()

def revoke_all(conn: sqlite3.Connection, user_id: str) -> None:
    conn.execute("UPDATE sessions SET revoked_at=? WHERE user_id=? AND revoked_at IS NULL", (now(), user_id)); conn.commit()

def sessions(conn: sqlite3.Connection, user_id: str) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT session_id,created_at,expires_at,revoked_at FROM sessions WHERE user_id=? ORDER BY created_at DESC", (user_id,)).fetchall()
    return [{"session_id": x[0], "created_at": x[1], "expires_at": x[2], "revoked": bool(x[3])} for x in rows]

def revoke_session(conn: sqlite3.Connection, user_id: str, session_id: str) -> bool:
    cur = conn.execute("UPDATE sessions SET revoked_at=? WHERE session_id=? AND user_id=? AND revoked_at IS NULL", (now(), session_id, user_id)); conn.commit(); return cur.rowcount == 1

def membership(conn: sqlite3.Connection, user_id: str, organization_id: str) -> Optional[dict[str, Any]]:
    row = conn.execute("SELECT membership_id,role,status FROM memberships WHERE user_id=? AND organization_id=?", (user_id, organization_id)).fetchone()
    return {"membership_id": row[0], "role": row[1], "status": row[2]} if row else None

def has_permission(conn: sqlite3.Connection, user_id: str, organization_id: str, permission: str) -> bool:
    item = membership(conn, user_id, organization_id)
    return bool(item and item["status"] == "active" and permission in PERMISSIONS.get(item["role"], set()))

def audit(conn: sqlite3.Connection, actor: Optional[str], organization: Optional[str], action: str, outcome: str, request_id: Optional[str], project: Optional[str] = None, target: Optional[str] = None) -> None:
    conn.execute("INSERT INTO audit_events VALUES(?,?,?,?,?,?,?,?,?)", (str(uuid.uuid4()), now(), actor, organization, project, action, target, outcome, request_id)); conn.commit()

def create_invitation(conn: sqlite3.Connection, organization_id: str, email: str, role: str, invited_by: str) -> tuple[dict[str, Any], str]:
    if role not in ROLES or role == "owner": raise ValueError("invitation role is not allowed")
    raw = secrets.token_urlsafe(40); iid, stamp = str(uuid.uuid4()), now(); expires = (datetime.now(timezone.utc) + timedelta(hours=48)).isoformat()
    conn.execute("INSERT INTO invitations VALUES(?,?,?,?,?,?,?,?)", (iid, organization_id, normalize_email(email), role, token_hash(raw), expires, invited_by, None)); conn.commit()
    return {"invitation_id": iid, "organization_id": organization_id, "email": normalize_email(email), "role": role, "expires_at": expires, "accepted": False}, raw

def accept_invitation(conn: sqlite3.Connection, raw: str, user_id: str, user_email: str) -> dict[str, Any]:
    row = conn.execute("SELECT invitation_id,organization_id,email,role,expires_at,accepted_at FROM invitations WHERE token_hash=?", (token_hash(raw),)).fetchone()
    if not row or row[5] or row[4] <= now() or row[2] != normalize_email(user_email): raise PermissionError("invalid or expired invitation")
    stamp = now(); conn.execute("INSERT OR REPLACE INTO memberships VALUES(?,?,?,?,?,?)", (str(uuid.uuid4()), user_id, row[1], row[3], "active", stamp)); conn.execute("UPDATE invitations SET accepted_at=? WHERE invitation_id=?", (stamp, row[0])); audit(conn, user_id, row[1], "invitation.acceptance", "success", None, target=row[0]); conn.commit()
    return {"organization_id": row[1], "role": row[3], "invitation_id": row[0]}
