"""Use the protected installer copy, never auto-execute a newly checked out branch."""

import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HOME = Path(__file__).resolve().parent
AUDIT = Path(os.environ["LOCALAPPDATA"]) / "CivicSense-AI/audit-venv/Scripts"


def security(repo):
    checks = {
        "history": [
            HOME / "gitleaks.exe",
            "git",
            ".",
            "--redact",
            "--log-opts=--all",
            "--no-banner",
        ],
        "staged": [
            HOME / "gitleaks.exe",
            "git",
            ".",
            "--staged",
            "--redact",
            "--no-banner",
        ],
        "static": [AUDIT / "bandit.exe", "-r", "backend", "ml", "scripts", "-lll"],
        "dependencies": [
            AUDIT / "pip-audit.exe",
            "--disable-pip",
            "--no-deps",
            "-r",
            "requirements-backend.txt",
            "-r",
            "requirements-tracking.txt",
            "-r",
            "requirements-training.txt",
        ],
        "web": [
            Path(os.environ["ProgramFiles"]) / "nodejs/node.exe",
            Path(os.environ["ProgramFiles"]) / "nodejs/node_modules/npm/bin/npm-cli.js",
            "audit",
            "--ignore-scripts",
            "--registry=https://registry.npmjs.org",
        ],
    }
    results = {}
    for name, cmd in checks.items():
        try:
            results[name] = subprocess.run(
                cmd,
                cwd=repo / "frontend" if name == "web" else repo,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=300,
            ).returncode
        except (OSError, subprocess.TimeoutExpired):
            results[name] = -1
    return results


def main(mode):
    status = HOME / (mode + ".json")
    result = {"started": datetime.now(timezone.utc).isoformat(), "state": "failed"}
    try:
        config = json.loads((HOME / "config.json").read_text())
        for file, digest in config["hashes"].items():
            if hashlib.sha256((HOME / file).read_bytes()).hexdigest() != digest:
                raise ValueError("Runner changed")
        repo = Path(config["repo"])
        if not (repo / ".git").is_dir() or repo.resolve() != repo:
            raise ValueError("Invalid repository")
        if mode == "backup":
            sys.path.insert(0, str(HOME))
            from scripts import private_backup

            private_backup.ROOT = repo
            result["snapshot"] = private_backup.backup(rebuild=False).name
        else:
            result["checks"] = security(repo)
            if any(result["checks"].values()):
                raise ValueError("Security check failed")
        result["state"] = "passed"
    except Exception as error:
        result["error"] = type(error).__name__
    result["finished"] = datetime.now(timezone.utc).isoformat()
    temp = status.with_suffix(".tmp")
    temp.write_text(json.dumps(result), encoding="utf8")
    temp.replace(status)
    if result["state"] != "passed" and os.name == "nt":
        # Only alert the signed-in operator. Never send reports externally.
        subprocess.run(
            [
                Path(os.environ["SystemRoot"]) / "System32/msg.exe",
                os.environ["USERNAME"],
                "/TIME:60",
                f"CivicSense {mode} failed. Check the protected daily report.",
            ],
            timeout=75,
            check=False,
        )
    return 0 if result["state"] == "passed" else 1


if __name__ == "__main__":
    if not sys.flags.isolated or sys.argv[1:] not in (["backup"], ["security"]):
        raise SystemExit("Use Python isolated mode and a single task name")
    raise SystemExit(main(sys.argv[1]))
