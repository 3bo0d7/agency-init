#!/usr/bin/env python3
"""Secret / credential pattern scan for a directory tree (stdlib only).

Usage:  python secret_audit.py <dir> [--allow SUBSTRING ...] [--json]
Exit 0 = clean, 1 = hits, 2 = bad usage. Read-only, no network.

Scans text files (skips .git, __pycache__, node_modules, .venv, binaries >5MB).
Patterns: API-key-like prefixes (OpenAI/Anthropic `sk-`, Google `AIza`, AWS
`AKIA`, GitHub `ghp_`/`github_pat_`, Slack `xox?-`), private-key PEM blocks,
`Bearer <token>` headers, JWTs. --allow skips lines containing a synthetic
placeholder substring (e.g. an example key in docs). Report hits as
path:line:pattern; use before sharing or committing any run tree.
"""
import argparse
import json
import os
import re
import sys

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".mypy_cache", ".pytest_cache"}
MAX_BYTES = 5 * 1024 * 1024

PATTERNS = [
    ("openai_like_key", re.compile(r"sk-[A-Za-z0-9_-]{16,}")),
    ("google_api_key", re.compile(r"AIza[0-9A-Za-z_-]{30,}")),
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("github_token", re.compile(r"ghp_[A-Za-z0-9]{30,}")),
    ("github_pat", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("slack_token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("private_key_pem", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("bearer_token", re.compile(r"Bearer\s+[A-Za-z0-9._-]{16,}")),
    ("jwt", re.compile(r"eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
]


def scan(root, allow=()):
    files = 0
    hits = []
    for r, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for n in names:
            p = os.path.join(r, n)
            try:
                if os.path.getsize(p) > MAX_BYTES:
                    continue
                raw = open(p, "rb").read()
            except OSError:
                continue
            if b"\x00" in raw[:8192]:
                continue
            txt = raw.decode("utf-8", errors="ignore")
            files += 1
            for i, line in enumerate(txt.splitlines(), 1):
                if any(s in line for s in allow):
                    continue
                for pname, rx in PATTERNS:
                    if rx.search(line):
                        hits.append({"file": p, "line": i, "pattern": pname,
                                     "snippet": line.strip()[:160]})
    return files, hits


def main():
    ap = argparse.ArgumentParser(description="Scan a directory tree for credential patterns.")
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--allow", action="append", default=[],
                    help="skip lines containing this substring (synthetic placeholders)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(a.path):
        print("not a directory:", a.path, file=sys.stderr)
        sys.exit(2)
    files, hits = scan(os.path.abspath(a.path), tuple(a.allow))
    if a.json:
        print(json.dumps({"root": os.path.abspath(a.path), "files_scanned": files,
                          "hits": hits}, indent=1))
    else:
        for h in hits:
            print(f"{h['file']}:{h['line']}: {h['pattern']}: {h['snippet']}")
        print(f"secret_audit: {files} files scanned, {len(hits)} hits")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
