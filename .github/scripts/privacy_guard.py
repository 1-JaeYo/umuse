#!/usr/bin/env python3
"""Fail when a tracked file could expose participant data or a credential.

    python3 .github/scripts/privacy_guard.py

Mirrors .gitignore and the "Artists are confidential" rules in CLAUDE.md. It reads
only what Git tracks, so ignored folders (the vault, raw/, results/, reference/) are
never opened. Findings name the file, line and kind of problem, never the value.
"""
import re
import subprocess
import sys
from pathlib import Path

AUDIO = {".mp3", ".wav", ".aif", ".aiff", ".flac", ".m4a", ".ogg", ".opus", ".aac", ".wma"}
KEYS = {".pem", ".p12", ".pfx", ".key"}
PRIVATE_FOLDERS = ("raw/", "results/", "reference/", "out/", "work/", "consents/",
                   "tools/vamp/", ".railway/", ".venv/")
ALLOWED_DATA = {"data/EXAMPLE.schema.json"}
SECRETS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"), "GitHub token"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,}"), "GitHub token"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), "API key"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key"),
    # A literal value assigned at the start of a line, as in a .env file. References
    # such as "$PASSWORD" or "${{ secrets.X }}" are allowed.
    (re.compile(r"^\s*(?:export\s+)?(?:UMUSE_PASSWORD|RAILWAY_(?:API_)?TOKEN)\s*=\s*[^\s$\"'{]"),
     "credential assignment"),
]
MAX_TEXT_BYTES = 2_000_000


def tracked():
    out = subprocess.run(["git", "ls-files", "-z"], check=True, capture_output=True).stdout
    return [p for p in out.decode().split("\0") if p]


def path_problems(path):
    name = Path(path).name
    suffix = Path(path).suffix.lower()
    if suffix in AUDIO:
        yield "audio file"
    if suffix in KEYS or name in {"id_rsa", "id_ed25519"}:
        yield "key or certificate file"
    if name == "participants.json":
        yield "participant identity file"
    if name.startswith(".env") and name != ".env.example":
        yield "environment file"
    if path.startswith(PRIVATE_FOLDERS):
        yield "file in a private, git-ignored folder"
    if path.startswith("data/") and path.endswith(".json") and path not in ALLOWED_DATA:
        yield "analysis data file"


def text_problems(path):
    file = Path(path)
    if not file.is_file() or file.stat().st_size > MAX_TEXT_BYTES:
        return
    raw = file.read_bytes()
    if b"\0" in raw[:8192]:
        return
    for number, line in enumerate(raw.decode("utf-8", "replace").splitlines(), 1):
        for pattern, kind in SECRETS:
            if pattern.search(line):
                yield number, kind


def main():
    problems = []
    for path in tracked():
        problems += [f"{path}: {kind}" for kind in path_problems(path)]
        problems += [f"{path}:{line}: possible {kind}" for line, kind in text_problems(path)]
    if problems:
        print("Privacy guard failed. Remove these from Git (and from history if pushed):")
        print("\n".join(f"  {p}" for p in problems))
        return 1
    print(f"Privacy guard passed: {len(tracked())} tracked files checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
