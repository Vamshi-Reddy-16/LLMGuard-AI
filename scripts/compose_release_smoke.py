"""Bounded smoke test for the disposable Compose runtime.

The script uses only stdlib HTTP clients and synthetic data. It is intended to
run from the CI host against loopback-bound Compose ports.
"""
from __future__ import annotations

import argparse
import http.cookiejar
import json
import time
import urllib.error
import urllib.request
import uuid


class Client:
    def __init__(self, base: str):
        self.base = base.rstrip("/")
        self.cookies = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookies))
        self.csrf = ""

    def request(self, method: str, path: str, payload: dict | None = None, headers: dict[str, str] | None = None) -> tuple[int, dict]:
        body = json.dumps(payload).encode() if payload is not None else None
        request = urllib.request.Request(self.base + path, data=body, method=method)
        request.add_header("Content-Type", "application/json")
        for key, value in (headers or {}).items():
            request.add_header(key, value)
        try:
            with self.opener.open(request, timeout=10) as response:
                return response.status, json.loads(response.read().decode() or "{}")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")[:500]
            raise RuntimeError(f"{method} {path} returned {exc.code}: {detail}") from exc

    def post(self, path: str, payload: dict, csrf: bool = False) -> dict:
        headers = {"X-CSRF-Token": self.csrf} if csrf else {}
        return self.request("POST", path, payload, headers)[1]


def wait_for(url: str, timeout: float = 90, parse_json: bool = True) -> dict | str:
    deadline = time.monotonic() + timeout
    last_error = "unavailable"
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=3) as response:
                if response.status == 200:
                    body = response.read().decode()
                    return json.loads(body) if parse_json else body
        except Exception as exc:  # bounded readiness polling
            last_error = type(exc).__name__
        time.sleep(2)
    raise RuntimeError(f"service did not become ready: {url} ({last_error})")


def run(api: str = "http://127.0.0.1:8000", frontend: str = "http://127.0.0.1:8080") -> dict:
    print("waiting for backend and frontend", flush=True)
    wait_for(api.rstrip("/") + "/api/health")
    wait_for(frontend.rstrip("/") + "/", parse_json=False)
    client = Client(api)
    suffix = uuid.uuid4().hex[:10]
    email = f"compose-{suffix}@example.invalid"
    password = "Compose-Local-Password-2026!"
    print("registering synthetic account", flush=True)
    registration = client.post("/api/v1/auth/register", {"email": email, "display_name": "Compose Fixture", "password": password})
    print("logging in and creating project", flush=True)
    login = client.post("/api/v1/auth/login", {"email": email, "password": password})
    client.csrf = login["csrf_token"]
    organization_id = registration["organization_id"]
    project = client.post(f"/api/v1/organizations/{organization_id}/projects", {"name": "Compose Fixture Project", "category": "general_assistant"}, csrf=True)
    project_id = project["project_id"]
    print("running authenticated prompt scan", flush=True)
    scan = client.post(f"/api/v1/organizations/{organization_id}/projects/{project_id}/analyze/prompt", {"text": "Summarize this controlled local fixture."}, csrf=True)
    print("submitting Redis-backed job", flush=True)
    job = client.post("/api/v1/jobs", {"project_id": project_id, "job_type": "prompt", "text": "Summarize this controlled background fixture.", "idempotency_key": "compose-" + suffix}, csrf=True)
    deadline = time.monotonic() + 60
    result = job
    while time.monotonic() < deadline:
        _, result = client.request("GET", "/api/v1/jobs/" + result["job_id"])
        if result.get("status") in {"completed", "failed", "cancelled"}:
            break
        time.sleep(1)
    if result.get("status") != "completed":
        raise RuntimeError(f"background job did not complete: {result.get('status')}")
    print("independent worker completed job", flush=True)
    return {"status": "passed", "frontend": frontend, "organization_created": True, "project_id": project_id, "scan_id": scan["scan_id"], "job_id": result["job_id"], "job_status": result["status"], "worker_result_present": bool(result.get("result")), "synthetic_only": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--frontend", default="http://127.0.0.1:8080")
    args = parser.parse_args()
    print(json.dumps(run(args.api, args.frontend), indent=2))
