"""Report local capability health without printing secrets or prompt contents."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import socket
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def command_available(name: str) -> bool:
    return shutil.which(name) is not None


def tcp_available(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False


def transformer_cached() -> bool:
    root = Path(os.getenv("HF_HOME", Path.home() / ".cache" / "huggingface"))
    snapshots = root / "hub/models--protectai--deberta-v3-base-prompt-injection-v2/snapshots"
    return any((path / "config.json").exists() and (path / "model.safetensors").exists() for path in snapshots.glob("*")) if snapshots.exists() else False


def main() -> int:
    modules = ("fastapi", "sklearn", "torch", "transformers", "pypdf", "sqlalchemy", "redis", "mcp", "mlflow", "dvc")
    report = {
        "python": sys.version.split()[0],
        "node_available": command_available("node"),
        "npm_available": command_available("npm"),
        "docker_available": command_available("docker"),
        "terraform_available": command_available("terraform"),
        "dependencies": {name: importlib.util.find_spec(name) is not None for name in modules},
        "frontend_lockfile": (ROOT / "frontend/package-lock.json").exists(),
        "database_file_present": (ROOT / "llmguard.sqlite3").exists(),
        "transformer_cache": transformer_cached(),
        "redis_tcp_local": tcp_available("127.0.0.1", 6379),
        "postgres_tcp_local": tcp_available("127.0.0.1", 5432),
        "gemini_key_configured": bool(os.getenv("GEMINI_API_KEY")),
        "configuration": {
            "auth_required": os.getenv("LLMGUARD_REQUIRE_AUTH", "false").lower() == "true",
            "job_mode": os.getenv("LLMGUARD_JOB_MODE", "local"),
            "database_url_present": bool(os.getenv("DATABASE_URL")),
        },
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
