#!/usr/bin/env python3
"""Analyze git history and diffs to recommend the next x.y.z Semantic Version.

Zero external dependencies (Python 3.9+ stdlib + git).
Spec: https://semver.org/ and https://www.conventionalcommits.org/en/v1.0.0/
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Optional

SEMVER_TAG_RE = re.compile(
    r"^(?P<prefix>.*?)(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<prerelease>[0-9A-Za-z.-]+))?"
    r"(?:\+(?P<build>[0-9A-Za-z.-]+))?$"
)

CC_HEADER_RE = re.compile(
    r"^(?P<type>[a-zA-Z][a-zA-Z0-9_-]*)"
    r"(?:\((?P<scope>[^()\r\n]+)\))?"
    r"(?P<breaking>!)?: (?P<desc>\S.*)$"
)

BREAKING_FOOTER_RE = re.compile(
    r"^(?:BREAKING CHANGE|BREAKING-CHANGE):[ \t]+(.+)",
    re.MULTILINE,
)

NON_SHIPPING_PATH_PATTERNS = (
    re.compile(r"(^|/)(README|CHANGELOG|CONTRIBUTING|LICENSE|SECURITY|AGENTS|CLAUDE)(\.[^/]+)?$", re.I),
    re.compile(r"(^|/)docs?/"),
    re.compile(r"(^|/)tests?/"),
    re.compile(r"(^|/)__tests__/"),
    re.compile(r"\.(md|mdx|rst|txt)$", re.I),
    re.compile(r"^\.github/"),
    re.compile(r"^\.githooks/"),
    re.compile(r"(^|/).*_test\.[a-z0-9]+$", re.I),
    re.compile(r"(^|/).*\.(test|spec)\.[a-z0-9]+$", re.I),
)

HIGH_RISK_SURFACE_PATTERNS = (
    ("manifest/deps", re.compile(r"(^|/)(Cargo\.toml|package\.json|pyproject\.toml|go\.mod|Directory\.Build\.props|.*\.csproj|CMakeLists\.txt|package\.blood)$")),
    ("schema/migration", re.compile(r"(^|/)(migrations?|schema|prisma)/|\.(sql|proto|graphql|openapi\.ya?ml)$", re.I)),
    ("installer/packaging", re.compile(r"(^|/)(packaging|installer|deploy|debian)/|\.(iss|spec|deb|rpm|nsi|wxs)$|PKGBUILD$", re.I)),
    ("cli/config", re.compile(r"(^|/)(cli|cmd|config|settings|options)[/.]", re.I)),
    ("public-api", re.compile(r"(^|/)(lib\.rs|mod\.rs|index\.[jt]sx?|__init__\.py|api[/.]|public[/.])")),
)

VERSION_FILE_CANDIDATES = (
    "Cargo.toml",
    "package.json",
    "pyproject.toml",
    "setup.cfg",
    "CMakeLists.txt",
    "PKGBUILD",
    "package.blood",
    "workspace.blood",
    "Directory.Build.props",
    "VERSION",
    "version",
    "CHANGELOG.md",
)

VERSION_VALUE_RE = re.compile(
    r'^(?:\s*(?:"version"|version)\s*[:=]\s*["\']|\s*pkgver\s*=\s*|\s*<Version>\s*|\s*#?define\s+\w*AppVersion\s+["\']|\s*AppVersion\s*=\s*|.*project\([^)]*VERSION\s+)(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?)',
    re.I | re.M,
)


@dataclass(frozen=True)
class SemVer:
    major: int
    minor: int
    patch: int
    prerelease: Optional[str] = None
    build: Optional[str] = None

    def core(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"

    def __str__(self) -> str:
        out = self.core()
        if self.prerelease:
            out += f"-{self.prerelease}"
        if self.build:
            out += f"+{self.build}"
        return out

    def bump(self, level: str, pre1_policy: str = "minor") -> tuple["SemVer", Optional[str]]:
        """Return (next_version, note) for level in {major, minor, patch, none}."""
        if level == "none":
            return SemVer(self.major, self.minor, self.patch), None
        if level == "major":
            if self.major == 0 and pre1_policy == "minor":
                return (
                    SemVer(0, self.minor + 1, 0),
                    "Pre-1.0 guard: breaking change mapped to minor (0.(y+1).0); "
                    "use 1.0.0 only on explicit maintainer sign-off.",
                )
            return SemVer(self.major + 1, 0, 0), None
        if level == "minor":
            return SemVer(self.major, self.minor + 1, 0), None
        if level == "patch":
            return SemVer(self.major, self.minor, self.patch + 1), None
        raise ValueError(f"Unknown bump level: {level}")


@dataclass
class CommitInfo:
    sha: str
    subject: str
    body: str
    cc_type: Optional[str] = None
    scope: Optional[str] = None
    breaking: bool = False
    breaking_reason: Optional[str] = None
    bucket: str = "unclassified"  # major, minor, patch, non_shipping, unclassified


@dataclass
class AnalysisResult:
    repo: str
    base_tag: Optional[str]
    tag_prefix: str
    current_version: Optional[SemVer]
    commit_range: str
    commit_count: int
    commits_by_bucket: dict[str, list[CommitInfo]] = field(default_factory=dict)
    changed_files: list[tuple[str, str]] = field(default_factory=list)
    only_non_shipping_files: bool = False
    high_risk_surfaces: dict[str, list[str]] = field(default_factory=dict)
    inferred_bump: str = "none"
    proposed_version: Optional[SemVer] = None
    proposed_tag: Optional[str] = None
    tag_collision: bool = False
    notes: list[str] = field(default_factory=list)
    version_files: list[dict[str, str]] = field(default_factory=list)


def run_git(repo: Path, *args: str, check: bool = True) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def parse_semver_tag(tag: str, required_prefix: Optional[str] = None) -> Optional[tuple[str, SemVer]]:
    if required_prefix is not None:
        if not tag.startswith(required_prefix):
            return None
        rest = tag[len(required_prefix):]
        m = SEMVER_TAG_RE.match(rest)
        if not m or m.group("prefix") != "":
            return None
        prefix = required_prefix
    else:
        m = SEMVER_TAG_RE.match(tag)
        if not m:
            return None
        prefix = m.group("prefix")
        if prefix not in ("", "v", "V") and not prefix.endswith(("-v", "@", "/")):
            return None

    ver = SemVer(
        major=int(m.group("major")),
        minor=int(m.group("minor")),
        patch=int(m.group("patch")),
        prerelease=m.group("prerelease"),
        build=m.group("build"),
    )
    return prefix, ver


def find_latest_release_tag(
    repo: Path,
    prefix: Optional[str] = None,
    include_prerelease: bool = False,
) -> Optional[tuple[str, str, SemVer]]:
    """Find the nearest reachable SemVer tag on HEAD's ancestry.

    Uses git describe first (fast, exact nearest tag) and falls back to sorting
    reachable SemVer tags by fewest commits to HEAD (tie-breaking by highest
    SemVer) so repos that restarted a version series (e.g. legacy v22.x -> v0.8.0)
    never pick an ancient higher-numbered tag.
    """
    candidates: list[tuple[str, str, SemVer]] = []
    out = run_git(repo, "tag", "--merged", "HEAD", "--sort=-creatordate")
    for raw in out.splitlines():
        tag = raw.strip()
        if not tag:
            continue
        parsed = parse_semver_tag(tag, required_prefix=prefix)
        if not parsed:
            continue
        detected_prefix, ver = parsed
        if ver.prerelease and not include_prerelease:
            continue
        candidates.append((tag, detected_prefix, ver))

    if not candidates:
        return None

    # Evaluate distance from HEAD for the newest tags (fast even on huge repos).
    pool = candidates[:40]
    scored: list[tuple[int, int, int, int, str, str, SemVer]] = []
    for tag, detected_prefix, ver in pool:
        try:
            dist = int(run_git(repo, "rev-list", "--count", f"{tag}..HEAD").strip())
        except (RuntimeError, ValueError):
            continue
        scored.append((dist, -ver.major, -ver.minor, -ver.patch, tag, detected_prefix, ver))

    if not scored:
        return candidates[0]
    scored.sort()
    _, _, _, _, best_tag, best_prefix, best_ver = scored[0]
    return best_tag, best_prefix, best_ver


def classify_commit(sha: str, subject: str, body: str) -> CommitInfo:
    info = CommitInfo(sha=sha[:10], subject=subject.strip(), body=body.strip())
    m = CC_HEADER_RE.match(info.subject)
    footer_match = BREAKING_FOOTER_RE.search(info.body)

    if m:
        info.cc_type = m.group("type").lower()
        info.scope = m.group("scope")
        is_breaking = bool(m.group("breaking")) or bool(footer_match)
        info.breaking = is_breaking
        if is_breaking:
            info.bucket = "major"
            info.breaking_reason = (
                footer_match.group(1).strip() if footer_match else "marked with ! in header"
            )
        elif info.cc_type == "feat":
            info.bucket = "minor"
        elif info.cc_type in ("fix", "perf", "security"):
            info.bucket = "patch"
        elif info.cc_type in ("docs", "test", "tests", "ci", "style", "chore", "refactor", "build"):
            info.bucket = "non_shipping"
        elif info.cc_type == "revert":
            info.bucket = "unclassified"
        else:
            info.bucket = "unclassified"
    else:
        if footer_match:
            info.breaking = True
            info.bucket = "major"
            info.breaking_reason = footer_match.group(1).strip()
        else:
            info.bucket = "unclassified"

    return info


def is_non_shipping_path(path: str) -> bool:
    return any(p.search(path) for p in NON_SHIPPING_PATH_PATTERNS)


def detect_high_risk_surfaces(files: Iterable[tuple[str, str]]) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for status, path in files:
        for label, rx in HIGH_RISK_SURFACE_PATTERNS:
            if rx.search(path):
                found.setdefault(label, []).append(f"{status} {path}")
    return found


def extract_cargo_version(text: str) -> str:
    section = ""
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            section = stripped
            continue
        if section in ("[package]", "[workspace.package]"):
            if re.match(r"^version\.workspace\s*=\s*true\b", stripped):
                return "workspace"
            m = re.match(r'^version\s*=\s*["\'](\d+\.\d+\.\d+[^"\']*)["\']', stripped)
            if m:
                return m.group(1)
    return "not-found"


def find_version_files(repo: Path) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    tracked = run_git(repo, "ls-files").splitlines()
    for rel in tracked:
        name = Path(rel).name
        if name not in VERSION_FILE_CANDIDATES and not name.endswith((".csproj", ".iss")):
            continue
        full = repo / rel
        if not full.is_file():
            continue
        try:
            text = full.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if name == "CHANGELOG.md":
            m = re.search(r"^##\s+\[?v?(\d+\.\d+\.\d+[^\s\]\)]*)\]?", text, re.MULTILINE)
            ver = m.group(1) if m else "unparsed"
        elif name == "Cargo.toml":
            ver = extract_cargo_version(text)
            if ver == "workspace":
                continue  # Inherits [workspace.package].version automatically
        elif name in ("VERSION", "version"):
            ver = text.strip().splitlines()[0] if text.strip() else "empty"
        else:
            m = VERSION_VALUE_RE.search(text)
            ver = m.group(1) if m else "not-found"
        results.append({"path": rel, "detected_version": ver})
    return results


def bump_rank(level: str) -> int:
    return {"none": 0, "patch": 1, "minor": 2, "major": 3}[level]


def analyze_repo(
    repo: Path,
    from_tag: Optional[str] = None,
    prefix: Optional[str] = None,
    pre1_policy: str = "minor",
    include_prerelease: bool = False,
    check_files: bool = False,
) -> AnalysisResult:
    notes: list[str] = []

    if from_tag:
        parsed = parse_semver_tag(from_tag, required_prefix=prefix)
        if not parsed:
            raise ValueError(f"Base tag {from_tag!r} does not look like a SemVer tag.")
        tag_prefix, current_ver = parsed
        base_tag: Optional[str] = from_tag
    else:
        found = find_latest_release_tag(repo, prefix=prefix, include_prerelease=include_prerelease)
        if found:
            base_tag, tag_prefix, current_ver = found
        else:
            base_tag = None
            tag_prefix = prefix if prefix is not None else "v"
            current_ver = None

    if current_ver and current_ver.build:
        notes.append(
            f"Base tag {base_tag!r} carries build metadata (+{current_ver.build}); "
            "verify fork vs upstream tag rules before tagging."
        )

    commit_range = f"{base_tag}..HEAD" if base_tag else "HEAD"
    raw_log = run_git(repo, "log", "--no-merges", "--format=%H%x1f%s%x1f%b%x1e", commit_range)
    buckets: dict[str, list[CommitInfo]] = {
        "major": [],
        "minor": [],
        "patch": [],
        "non_shipping": [],
        "unclassified": [],
    }
    commit_count = 0
    for rec in raw_log.split("\x1e"):
        if not rec.strip():
            continue
        parts = rec.strip("\n\r").split("\x1f", 2)
        if len(parts) < 2:
            continue
        commit_count += 1
        sha = parts[0].strip()
        subject = parts[1].strip()
        body = parts[2] if len(parts) > 2 else ""
        info = classify_commit(sha, subject, body)
        buckets[info.bucket].append(info)

    changed_files: list[tuple[str, str]] = []
    if base_tag:
        raw_diff = run_git(repo, "diff", "--name-status", f"{base_tag}..HEAD")
        for line in raw_diff.splitlines():
            if not line.strip():
                continue
            parts = line.split("\t")
            status = parts[0].strip()
            path = parts[-1].strip()
            changed_files.append((status, path))
    else:
        for path in run_git(repo, "ls-files").splitlines():
            if path.strip():
                changed_files.append(("A", path.strip()))

    only_non_shipping = bool(changed_files) and all(is_non_shipping_path(p) for _, p in changed_files)
    high_risk = detect_high_risk_surfaces(changed_files)

    # Determine bump level from commits + diff guardrails
    inferred = "none"
    if buckets["major"]:
        inferred = "major"
    elif buckets["minor"]:
        inferred = "minor"
    elif buckets["patch"]:
        inferred = "patch"
    elif commit_count > 0 and not only_non_shipping:
        # Shipped files changed without conventional feat/fix markers; require audit, default patch
        inferred = "patch"
        notes.append(
            "Shipped files changed without conventional feat/fix commits; "
            "defaulted to patch (z) — inspect the diff for features or breaking changes."
        )

    if only_non_shipping and inferred != "none":
        notes.append(
            f"Commit headers suggested {inferred}, but every changed path matches non-shipping "
            "(docs/tests/CI). Confirm whether a release or minor/major bump is actually warranted."
        )

    if buckets["unclassified"]:
        notes.append(
            f"{len(buckets['unclassified'])} commit(s) are non-conventional or reverts; "
            "inspect them manually before finalizing x.y.z."
        )

    if high_risk:
        notes.append(
            "High-risk contract files changed ("
            + ", ".join(sorted(high_risk.keys()))
            + "); inspect the diff for silent breaking changes."
        )

    # Compute proposed version
    proposed_ver: Optional[SemVer] = None
    proposed_tag: Optional[str] = None
    tag_collision = False

    if current_ver is None:
        if commit_count > 0:
            proposed_ver = SemVer(0, 1, 0)
            inferred = "minor"
            notes.append("No prior SemVer tag found; defaulting initial release to 0.1.0 (use 1.0.0 only if stable).")
    else:
        proposed_ver, pre1_note = current_ver.bump(inferred, pre1_policy=pre1_policy)
        if pre1_note:
            notes.append(pre1_note)

    if proposed_ver is not None and inferred != "none":
        proposed_tag = f"{tag_prefix}{proposed_ver.core()}"
        existing = run_git(repo, "tag", "-l", proposed_tag).strip()
        if existing:
            tag_collision = True
            notes.append(
                f"Tag collision: {proposed_tag!r} already exists locally. "
                "Never reuse a tag; uprev z or inspect tag history."
            )

    version_files = find_version_files(repo) if check_files else []

    return AnalysisResult(
        repo=str(repo),
        base_tag=base_tag,
        tag_prefix=tag_prefix,
        current_version=current_ver,
        commit_range=commit_range,
        commit_count=commit_count,
        commits_by_bucket=buckets,
        changed_files=changed_files,
        only_non_shipping_files=only_non_shipping,
        high_risk_surfaces=high_risk,
        inferred_bump=inferred,
        proposed_version=proposed_ver,
        proposed_tag=proposed_tag,
        tag_collision=tag_collision,
        notes=notes,
        version_files=version_files,
    )


def format_markdown(res: AnalysisResult) -> str:
    lines: list[str] = []
    if res.proposed_tag:
        lines.append(f"## Version Assignment Proposal: `{res.proposed_tag}` (`{res.inferred_bump}`)")
    else:
        lines.append("## Version Assignment Proposal: no bump (`none`)")
    lines.append("")
    lines.append(f"- **Base tag:** `{res.base_tag or 'none'}`" + (f" (`{res.current_version}`)" if res.current_version else ""))
    lines.append(f"- **Commit range:** `{res.commit_range}` ({res.commit_count} non-merge commits)")
    lines.append(f"- **Changed files:** {len(res.changed_files)} ({'non-shipping only' if res.only_non_shipping_files else 'includes shipped paths'})")
    if res.proposed_tag:
        lines.append(f"- **Local tag collision:** {'YES — DO NOT REUSE' if res.tag_collision else 'none'}")

    if res.notes:
        lines.append("")
        lines.append("### Audit Notes")
        for note in res.notes:
            lines.append(f"- {note}")

    lines.append("")
    lines.append("### Commit Signals")
    for label, key in (
        ("Major (breaking)", "major"),
        ("Minor (features)", "minor"),
        ("Patch (fixes/perf)", "patch"),
        ("Unclassified / Reverts (review manually)", "unclassified"),
        ("Non-shipping (docs/test/ci/chore/refactor)", "non_shipping"),
    ):
        items = res.commits_by_bucket.get(key, [])
        lines.append(f"- **{label}:** {len(items)}")
        for c in items[:10]:
            extra = f" — {c.breaking_reason}" if c.breaking_reason else ""
            lines.append(f"  - `{c.sha}` {c.subject}{extra}")
        if len(items) > 10:
            lines.append(f"  - ... and {len(items) - 10} more")

    if res.high_risk_surfaces:
        lines.append("")
        lines.append("### High-Risk Diff Surfaces (Check for Silent Breaking Changes)")
        for category, paths in sorted(res.high_risk_surfaces.items()):
            preview = ", ".join(f"`{p}`" for p in paths[:6])
            more = f" (+{len(paths) - 6} more)" if len(paths) > 6 else ""
            lines.append(f"- **{category}:** {preview}{more}")

    if res.version_files:
        lines.append("")
        lines.append("### Version-Bearing Files Detected")
        for vf in res.version_files:
            lines.append(f"- `{vf['path']}` (detected: `{vf['detected_version']}`)")

    return "\n".join(lines)


def to_json_dict(res: AnalysisResult) -> dict:
    return {
        "repo": res.repo,
        "base_tag": res.base_tag,
        "tag_prefix": res.tag_prefix,
        "current_version": str(res.current_version) if res.current_version else None,
        "commit_range": res.commit_range,
        "commit_count": res.commit_count,
        "inferred_bump": res.inferred_bump,
        "proposed_version": res.proposed_version.core() if res.proposed_version else None,
        "proposed_tag": res.proposed_tag,
        "tag_collision": res.tag_collision,
        "changed_file_count": len(res.changed_files),
        "only_non_shipping_files": res.only_non_shipping_files,
        "high_risk_surfaces": res.high_risk_surfaces,
        "notes": res.notes,
        "buckets": {
            k: [
                {
                    "sha": c.sha,
                    "subject": c.subject,
                    "type": c.cc_type,
                    "scope": c.scope,
                    "breaking": c.breaking,
                    "breaking_reason": c.breaking_reason,
                }
                for c in v
            ]
            for k, v in res.commits_by_bucket.items()
        },
        "version_files": res.version_files,
    }


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Analyze git commits and diffs to assign the next x.y.z Semantic Version."
    )
    parser.add_argument("--repo", default=".", help="Path to the git repository (default: .)")
    parser.add_argument("--from-tag", default=None, help="Explicit base tag instead of auto-detecting")
    parser.add_argument("--prefix", default=None, help="Required tag prefix (e.g. 'v' or 'pkg-v')")
    parser.add_argument(
        "--pre1-policy",
        choices=("minor", "major"),
        default="minor",
        help="How breaking changes behave when major == 0 (default: minor -> 0.(y+1).0)",
    )
    parser.add_argument(
        "--include-prerelease",
        action="store_true",
        help="Allow pre-release tags as base tags when auto-detecting",
    )
    parser.add_argument(
        "--check-files",
        action="store_true",
        help="List version-bearing files in the repository",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    repo = Path(args.repo).resolve()
    if not (repo / ".git").exists():
        # Support worktrees or subdirectories inside a git repo
        try:
            top = run_git(repo, "rev-parse", "--show-toplevel").strip()
            repo = Path(top)
        except RuntimeError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

    try:
        res = analyze_repo(
            repo=repo,
            from_tag=args.from_tag,
            prefix=args.prefix,
            pre1_policy=args.pre1_policy,
            include_prerelease=args.include_prerelease,
            check_files=args.check_files,
        )
    except (RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(to_json_dict(res), indent=2))
    else:
        print(format_markdown(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
