"""Record deployment capability and local resource observations without provisioning anything."""
from __future__ import annotations

import importlib.util
import json
import platform
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def command(name: str) -> dict[str, object]:
    path = shutil.which(name)
    if not path:
        return {"available": False}
    try:
        version = subprocess.run([name, "--version"], capture_output=True, text=True, timeout=5, check=False)
        return {"available": True, "path": path, "version": (version.stdout or version.stderr).splitlines()[0][:160]}
    except Exception as exc:
        return {"available": True, "path": path, "version_error": type(exc).__name__}


def size(path: Path) -> int | None:
    if not path.exists():
        return None
    if path.is_file():
        return path.stat().st_size
    return sum(item.stat().st_size for item in path.rglob("*") if item.is_file())


def main() -> None:
    result = {
        "version": "phase17-infrastructure-audit-v1",
        "platform": {"system": platform.system(), "release": platform.release(), "machine": platform.machine(), "python": platform.python_version()},
        "tools": {name: command(name) for name in ("docker", "terraform", "psql", "redis-cli", "chromium", "google-chrome")},
        "optional_python": {name: bool(importlib.util.find_spec(name)) for name in ("sqlalchemy", "psycopg", "redis", "playwright")},
        "observed_sizes_bytes": {str(path.relative_to(ROOT)): size(path) for path in (ROOT / "models", ROOT / "frontend" / "dist", ROOT / "reports", ROOT / "llmguard.sqlite3") if path.exists()},
        "capability_matrix": {
            "sqlite_local": "implemented_and_verified",
            "postgresql_server": "implemented_configuration_unverified_here",
            "redis_server": "implemented_fallback_only_unverified_here",
            "broker_workers": "local_thread_executor_only_unverified_distributed_mode",
            "docker_runtime": "configuration_present_unverified_here",
            "browser_qa": "test_plan_unverified_no_local_browser",
            "mcp": "controlled_compatibility_simulation",
            "aws": "architecture_only_no_resources_provisioned",
        },
        "limitations": [
            "This script is diagnostic only and never provisions cloud resources.",
            "SQLite-backed application repositories remain the verified persistence path; SQLAlchemy health is a separate portability boundary.",
        ],
    }
    out = ROOT / "reports" / "phase17-infrastructure-audit.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
