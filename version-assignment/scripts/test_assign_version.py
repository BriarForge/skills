#!/usr/bin/env python3
"""Unit and integration tests for assign-version.py."""

from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "assign-version.py"
SPEC = importlib.util.spec_from_file_location("assign_version", SCRIPT_PATH)
assert SPEC and SPEC.loader
MOD = importlib.util.module_from_spec(SPEC)
import sys
sys.modules["assign_version"] = MOD
SPEC.loader.exec_module(MOD)


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )


def init_repo(tmp: str) -> Path:
    repo = Path(tmp)
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.name", "Test User")
    git(repo, "config", "user.email", "test@example.com")
    (repo / "src").mkdir()
    (repo / "src" / "main.py").write_text("print('v1')\n", encoding="utf-8")
    (repo / "package.json").write_text('{"name": "demo", "version": "1.2.3"}\n', encoding="utf-8")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "chore: initial import")
    return repo


class TestSemVerMath(unittest.TestCase):
    def test_standard_bumps(self) -> None:
        v = MOD.SemVer(1, 2, 3)
        self.assertEqual(v.bump("patch")[0].core(), "1.2.4")
        self.assertEqual(v.bump("minor")[0].core(), "1.3.0")
        self.assertEqual(v.bump("major")[0].core(), "2.0.0")
        self.assertEqual(v.bump("none")[0].core(), "1.2.3")

    def test_pre1_guard_defaults_to_minor(self) -> None:
        v = MOD.SemVer(0, 8, 2)
        nxt, note = v.bump("major", pre1_policy="minor")
        self.assertEqual(nxt.core(), "0.9.0")
        self.assertIsNotNone(note)

    def test_pre1_major_override(self) -> None:
        v = MOD.SemVer(0, 8, 2)
        nxt, note = v.bump("major", pre1_policy="major")
        self.assertEqual(nxt.core(), "1.0.0")
        self.assertIsNone(note)

    def test_tag_parsing(self) -> None:
        self.assertEqual(MOD.parse_semver_tag("v1.2.3"), ("v", MOD.SemVer(1, 2, 3)))
        self.assertEqual(MOD.parse_semver_tag("0.1.2+fork.1"), ("", MOD.SemVer(0, 1, 2, None, "fork.1")))
        self.assertEqual(MOD.parse_semver_tag("pkg-v2.0.0-rc.1"), ("pkg-v", MOD.SemVer(2, 0, 0, "rc.1", None)))
        self.assertIsNone(MOD.parse_semver_tag("not-a-tag"))


class TestGitIntegration(unittest.TestCase):
    def test_patch_minor_major_progression(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = init_repo(tmp)
            git(repo, "tag", "v1.2.3")

            # Patch commit
            (repo / "src" / "main.py").write_text("print('fix')\n", encoding="utf-8")
            git(repo, "add", ".")
            git(repo, "commit", "-m", "fix(core): handle empty input")
            res = MOD.analyze_repo(repo, check_files=True)
            self.assertEqual(res.inferred_bump, "patch")
            self.assertEqual(res.proposed_tag, "v1.2.4")
            self.assertTrue(any(f["path"] == "package.json" for f in res.version_files))

            # Minor commit overrides patch
            (repo / "src" / "main.py").write_text("print('feat')\n", encoding="utf-8")
            git(repo, "add", ".")
            git(repo, "commit", "-m", "feat(cli): add --json output")
            res = MOD.analyze_repo(repo)
            self.assertEqual(res.inferred_bump, "minor")
            self.assertEqual(res.proposed_tag, "v1.3.0")

            # Breaking commit overrides minor
            (repo / "src" / "main.py").write_text("print('breaking')\n", encoding="utf-8")
            git(repo, "add", ".")
            git(repo, "commit", "-m", "feat(api)!: remove legacy v1 mode")
            res = MOD.analyze_repo(repo)
            self.assertEqual(res.inferred_bump, "major")
            self.assertEqual(res.proposed_tag, "v2.0.0")

    def test_breaking_footer_on_pre1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = init_repo(tmp)
            git(repo, "tag", "v0.8.0")
            (repo / "src" / "main.py").write_text("print('v2')\n", encoding="utf-8")
            git(repo, "add", ".")
            git(
                repo,
                "commit",
                "-m",
                "refactor(config): change config format",
                "-m",
                "BREAKING CHANGE: old INI files are no longer read",
            )
            res_default = MOD.analyze_repo(repo, pre1_policy="minor")
            self.assertEqual(res_default.inferred_bump, "major")
            self.assertEqual(res_default.proposed_tag, "v0.9.0")
            self.assertTrue(any("Pre-1.0 guard" in n for n in res_default.notes))

            res_major = MOD.analyze_repo(repo, pre1_policy="major")
            self.assertEqual(res_major.proposed_tag, "v1.0.0")

    def test_non_shipping_docs_only_warns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = init_repo(tmp)
            git(repo, "tag", "v1.0.0")
            (repo / "README.md").write_text("# Demo\n", encoding="utf-8")
            git(repo, "add", ".")
            git(repo, "commit", "-m", "docs: add readme")
            res = MOD.analyze_repo(repo)
            self.assertEqual(res.inferred_bump, "none")
            self.assertTrue(res.only_non_shipping_files)
            self.assertIsNone(res.proposed_tag)

    def test_no_prior_tag_defaults_to_0_1_0(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = init_repo(tmp)
            res = MOD.analyze_repo(repo)
            self.assertEqual(res.proposed_tag, "v0.1.0")

    def test_nearest_tag_beats_older_higher_legacy_tag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = init_repo(tmp)
            git(repo, "tag", "v22.0.0")
            (repo / "src" / "main.py").write_text("print('rewrite')\n", encoding="utf-8")
            git(repo, "add", ".")
            git(repo, "commit", "-m", "feat: rewrite")
            git(repo, "tag", "v0.8.0")
            (repo / "src" / "main.py").write_text("print('fix')\n", encoding="utf-8")
            git(repo, "add", ".")
            git(repo, "commit", "-m", "fix: small bug")
            res = MOD.analyze_repo(repo)
            self.assertEqual(res.base_tag, "v0.8.0")
            self.assertEqual(res.proposed_tag, "v0.8.1")

    def test_cargo_version_ignores_dependencies_and_skips_workspace_inherited(self) -> None:
        root_toml = '[workspace.package]\nversion = "0.8.0"\n[workspace.dependencies]\nserde = { version = "1.0.200" }\n'
        member_toml = '[package]\nname = "sub"\nversion.workspace = true\n[dependencies]\nregex = { version = "9.0.5" }\n'
        self.assertEqual(MOD.extract_cargo_version(root_toml), "0.8.0")
        self.assertEqual(MOD.extract_cargo_version(member_toml), "workspace")


if __name__ == "__main__":
    unittest.main()
