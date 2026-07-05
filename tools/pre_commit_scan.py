# SPDX-License-Identifier: MIT
"""
pre_commit_scan.py — privacy guard.

Scans every trackable file in the repo and BLOCKS (exit 1) if it finds
anything that looks like personal data or a secret: email addresses, API
keys, cookies, personal Windows/Unix home paths, tokens. Run before every
commit/push.

Usage:
    python tools/pre_commit_scan.py           # scan the whole repo
    python tools/pre_commit_scan.py file...   # scan specific files
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PATTERNS = {
    "email":          re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "groq_key":       re.compile(r"gsk_[A-Za-z0-9]{20,}"),
    "openai_key":     re.compile(r"sk-[A-Za-z0-9]{20,}"),
    "openrouter_key": re.compile(r"sk-or-v\d"),
    "google_key":     re.compile(r"AIza[A-Za-z0-9_\-]{30,}"),
    "bearer_token":   re.compile(r"Bearer\s+[A-Za-z0-9._\-]{20,}"),
    "win_userpath":   re.compile(r"[Cc]:\\Users\\[A-Za-z0-9]+"),
    "win_userpath2":  re.compile(r"C:/Users/[A-Za-z0-9]+"),
    "unix_home":      re.compile(r"/home/[A-Za-z0-9_\-]+"),
    "cookie_blob":    re.compile(r'"(value|access_token|refresh_token)"\s*:\s*"[^"]{20,}"'),
}

SKIP_DIRS = {".git", "__pycache__", "node_modules", "private"}
SKIP_EXT = {".mp3", ".wav", ".png", ".jpg", ".jpeg", ".ico", ".pyc", ".webm"}
ALLOW = re.compile(r"(example|placeholder|YOUR_|EXAMPLE|user@example|your-org)", re.I)


def iter_files(args):
    if args:
        for a in args:
            yield Path(a)
        return
    for p in ROOT.rglob("*"):
        if p.is_file() and not (set(p.parts) & SKIP_DIRS) and p.suffix not in SKIP_EXT:
            yield p


def main():
    findings = []
    for f in iter_files(sys.argv[1:]):
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for ln, line in enumerate(text.splitlines(), 1):
            for name, pat in PATTERNS.items():
                for m in pat.finditer(line):
                    if ALLOW.search(line):
                        continue
                    findings.append((f, ln, name, m.group()[:40]))

    if findings:
        print("[BLOCKED] possible personal data / secrets found in this public repo:")
        for f, ln, name, snip in findings:
            rel = f.relative_to(ROOT) if ROOT in f.parents else f
            print(f"   {rel}:{ln}  [{name}]  {snip}")
        print(f"\n{len(findings)} findings. Remove or replace with a placeholder before committing.")
        sys.exit(1)

    print("[OK] Clean — no personal data or secrets detected. Safe to commit.")
    sys.exit(0)


if __name__ == "__main__":
    main()
