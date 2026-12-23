"""Prepare a local development checkout without overwriting user state.

The script creates a virtual environment only when one does not exist. It does
not delete or migrate an existing database and does not download model weights.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import venv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str], cwd: Path = ROOT) -> None:
    print("$", " ".join(command))
    subprocess.run(command, cwd=cwd, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-frontend", action="store_true")
    parser.add_argument("--skip-install", action="store_true")
    args = parser.parse_args()

    env_dir = ROOT / ".venv"
    if not env_dir.exists():
        print(f"Creating {env_dir}; existing files are not modified.")
        venv.EnvBuilder(with_pip=True).create(env_dir)
    python = env_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        raise SystemExit(f"Virtual-environment interpreter not found: {python}")
    if not args.skip_install:
        # Python 3.9 distributions can bootstrap an old pip that cannot handle
        # modern editable-install metadata reliably. The upgrade is scoped to
        # the new/reused project venv and never touches the system interpreter.
        run([str(python), "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel"])
        run([str(python), "-m", "pip", "install", "-r", "requirements.txt", "-e", "."])
    if not args.skip_frontend:
        npm = "npm.cmd" if os.name == "nt" else "npm"
        if not shutil_which(npm):
            raise SystemExit("npm is required for the frontend; use --skip-frontend for backend-only setup")
        run([npm, "ci"], ROOT / "frontend")
    # Importing the API initializer creates only missing tables in the selected
    # local database. No rows are deleted and no model download is attempted.
    env = os.environ.copy()
    env.setdefault("LLMGUARD_DB_PATH", str(ROOT / "llmguard.sqlite3"))
    code = "from llmguard.api import db; c=db(); c.close(); print('database initialized')"
    subprocess.run([str(python), "-c", code], cwd=ROOT, env={**env, "PYTHONPATH": str(ROOT / "backend")}, check=True)
    print("Setup complete. Run `make doctor` and `make demo` next.")
    return 0


def shutil_which(command: str) -> str | None:
    import shutil

    return shutil.which(command)


if __name__ == "__main__":
    raise SystemExit(main())
