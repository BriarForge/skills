#!/usr/bin/env python3
"""Block sensitive content from entering this public repository.

Usage:
  check-public-safe.py --staged     scan files staged for commit (pre-commit hook)
  check-public-safe.py --all        scan every tracked file (CI)
  check-public-safe.py PATH...      scan the given files

Two kinds of checks:
  1. Generic patterns, kept in this file: private keys, API tokens, personal home
     paths, real email addresses, Discord-style IDs, phone numbers, private IPs.
  2. Private terms (names, addresses, account details) that must never appear.
     These are NOT stored in the repo. They are read, one per line, from:
       - $PUBLIC_SAFE_TERMS (newline-separated; used by CI from a repo secret), or
       - $PUBLIC_SAFE_TERMS_FILE, or
       - ~/.config/briarforge/private-terms.txt
     Matching is case-insensitive. Lines starting with # are ignored.
     Matches are reported by term number only, so the term itself is never printed.

A line can opt out of the generic patterns (never of private terms) by containing
the marker `public-safe: allow`. Use it only for deliberate placeholder examples.

Exit codes: 0 clean, 1 findings, 2 usage or setup error.
"""
import os
import re
import subprocess
import sys

GENERIC = [
    ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("ssh public key", r"\bssh-(?:ed25519|rsa|dss) AAAA[0-9A-Za-z+/]{20,}"),
    ("GitHub token", r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}"),
    ("API key (sk-)", r"\bsk-(?:ant-|proj-|or-)?[A-Za-z0-9_-]{24,}"),
    ("Slack token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("AWS key", r"\bAKIA[0-9A-Z]{16}\b"),
    ("Google API key", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("JWT", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    ("Discord bot token", r"\b[MN][A-Za-z0-9_-]{23,25}\.[A-Za-z0-9_-]{6}\.[A-Za-z0-9_-]{27,}"),
    ("assigned secret", r"(?i)\b(?:password|passwd|secret|token|api[_-]?key|access[_-]?token|auth[_-]?token)\b\s*[:=]\s*[\"']?(?![\"']?\$|[\"']?<|[\"']?\{)[A-Za-z0-9_\-./+=]{12,}"),
    ("personal home path", r"(?:/home|/Users)/(?!user\b|username\b|you\b|me\b|runner\b|<)[a-z][a-z0-9_-]{1,31}/|C:\\Users\\(?!user\b|username\b|<)[A-Za-z]"),
    ("email address", r"\b[A-Za-z0-9._%+-]+@(?!(?:[A-Za-z0-9-]+\.)*(?:example\.(?:com|org|net)|test|invalid|localhost)\b)(?!users\.noreply\.github\.com\b)(?!noreply\.)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b"),
    ("Discord/Twitter ID", r"(?<![0-9A-Za-z])[0-9]{17,20}(?![0-9A-Za-z])"),
    ("phone number", r"(?<![0-9])(?:\+61\s?4|\b04)\d{2}[\s-]?\d{3}[\s-]?\d{3}(?![0-9])|\+\d{1,3}[\s-]\(?\d{2,4}\)?[\s-]\d{3,4}[\s-]\d{3,4}"),
    ("private IP", r"\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d{1,3}\.\d{1,3}(?:\.\d{1,3})?\b"),
]
GENERIC = [(name, re.compile(rx)) for name, rx in GENERIC]
ALLOW_MARKER = "public-safe: allow"
SELF = "scripts/check-public-safe.py"
DEFAULT_TERMS_FILE = os.path.expanduser("~/.config/briarforge/private-terms.txt")


def load_terms():
    raw = os.environ.get("PUBLIC_SAFE_TERMS")
    source = "PUBLIC_SAFE_TERMS"
    if not raw:
        path = os.environ.get("PUBLIC_SAFE_TERMS_FILE", DEFAULT_TERMS_FILE)
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                raw, source = f.read(), path
    if not raw:
        return [], None
    terms = [t.strip() for t in raw.splitlines() if t.strip() and not t.strip().startswith("#")]
    return terms, source


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def targets(argv):
    if argv == ["--staged"]:
        names = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").split(b"\0")
        return [(n.decode(), lambda n=n: git("show", ":" + n.decode())) for n in names if n]
    if argv == ["--all"]:
        names = git("ls-files", "-z").split(b"\0")
        return [(n.decode(), lambda n=n: open(n, "rb").read()) for n in names if n]
    if argv and not any(a.startswith("--") for a in argv):
        return [(p, lambda p=p: open(p, "rb").read()) for p in argv]
    print(__doc__, file=sys.stderr)
    sys.exit(2)


def main():
    files = targets(sys.argv[1:])
    terms, source = load_terms()
    term_rx = [re.compile(r"(?i)(?<![A-Za-z0-9])" + re.escape(t) + r"(?![A-Za-z0-9])") for t in terms]
    if not terms:
        msg = ("no private-terms list found (set PUBLIC_SAFE_TERMS, PUBLIC_SAFE_TERMS_FILE, or create "
               + DEFAULT_TERMS_FILE + "); only generic patterns were checked")
        if os.environ.get("PUBLIC_SAFE_REQUIRE_TERMS") == "1":
            print("public-safe: ERROR: " + msg, file=sys.stderr)
            return 2
        print("public-safe: warning: " + msg, file=sys.stderr)

    findings = 0
    for name, read in files:
        # Private terms also apply to file paths.
        for i, rx in enumerate(term_rx, 1):
            if rx.search(name):
                print(f"{name}: file path contains private term #{i}")
                findings += 1
        try:
            data = read()
        except (OSError, subprocess.CalledProcessError):
            continue
        if b"\0" in data[:8192]:
            continue  # binary
        text = data.decode("utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), 1):
            for i, rx in enumerate(term_rx, 1):
                if rx.search(line):
                    print(f"{name}:{lineno}: private term #{i}")
                    findings += 1
            if name == SELF or ALLOW_MARKER in line:
                continue
            for label, rx in GENERIC:
                m = rx.search(line)
                if m:
                    shown = m.group(0)
                    shown = shown[:6] + "…" if len(shown) > 10 else shown
                    print(f"{name}:{lineno}: {label} ({shown})")
                    findings += 1

    if findings:
        print(f"\npublic-safe: {findings} finding(s). This repository is public: remove them before "
              "committing. See AGENTS.md.", file=sys.stderr)
        return 1
    where = f" + {len(terms)} private terms from {source}" if terms else ""
    print(f"public-safe: {len(files)} file(s) clean (generic patterns{where})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
