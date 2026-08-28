#!/usr/bin/env python3
"""Scan a local tree for secrets that should not be committed."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "dist", "build", "__pycache__", ".venv", "venv"}
SKIP_SUFFIX = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".zip", ".gz"}

PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "looks like an AWS access key"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "looks like a GitHub token"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "looks like a Slack token"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "private key block"),
    (re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"]{8,}['\"]"), "hard-coded secret assignment"),
]


def should_skip(path: Path) -> bool:
    if path.suffix.lower() in SKIP_SUFFIX:
        return True
    return any(part in SKIP_DIRS for part in path.parts)


def scan(root: Path, strict: bool) -> int:
    hits = 0
    for path in root.rglob("*"):
        if not path.is_file() or should_skip(path):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = path.relative_to(root)
        if path.name.startswith(".env") and path.name != ".env.example":
            print(f"{rel}: dotenv file — keep it out of git")
            hits += 1
        for rx, why in PATTERNS:
            if rx.search(text):
                print(f"{rel}: {why}")
                hits += 1
                break
    if hits:
        print(f"\n{hits} issue(s). Fix or add to .gitignore before you push.")
        return 1
    print("clean — no obvious secrets")
    return 0 if not strict else 0


def main() -> None:
    p = argparse.ArgumentParser(description="Find secrets in a local project tree.")
    p.add_argument("root", nargs="?", default=".", help="folder to scan")
    p.add_argument("--strict", action="store_true", help="reserved for CI (same checks today)")
    args = p.parse_args()
    raise SystemExit(scan(Path(args.root).resolve(), args.strict))


if __name__ == "__main__":
    main()
