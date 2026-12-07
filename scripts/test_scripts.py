#!/usr/bin/env python3
"""Behavior tests for puquan-skills maintenance and gate scripts."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
GATE_SCRIPT = REPO_ROOT / "skills" / "productivity" / "unslop" / "scripts" / "gate.py"
VALID_SHA = "a" * 40


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


check_skills = load_module("check_skills", SCRIPTS_DIR / "check-skills.py")
check_upstreams = load_module("check_upstreams", SCRIPTS_DIR / "check-upstreams.py")


def build_minimal_repo(
    root: Path,
    *,
    skill_md: str,
    extra_files: dict[str, str] | None = None,
    invocation: str = "model",
    upstream_key: str = "demo",
    synced_sha: str = VALID_SHA,
    scanned_sha: str = VALID_SHA,
    readme_section: str = "Model-invoked",
) -> None:
    skill_dir = root / "skills" / "engineering" / "sample"
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")

    for rel, content in (extra_files or {}).items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    manifest = {
        "upstreams": {
            "demo": {
                "repo": "https://example.com/demo.git",
                "branch": "main",
                "last_scanned_sha": scanned_sha,
            }
        },
        "skills": {
            "sample": {
                "local_path": "skills/engineering/sample",
                "invocation": invocation,
                "relationship": "customized-fork",
                "sources": [
                    {
                        "upstream": upstream_key,
                        "paths": ["skills/sample"],
                        "last_synced_sha": synced_sha,
                        "last_synced_at": "2026-12-07",
                    }
                ],
            }
        },
    }
    (root / "upstreams.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (root / "README.md").write_text(
        f"# Test\n\n### {readme_section}\n\n- [sample](./skills/engineering/sample/SKILL.md)\n",
        encoding="utf-8",
    )
    (root / "skills" / "engineering" / "README.md").write_text(
        f"# Engineering\n\n## {readme_section}\n\n- [sample](./sample/SKILL.md)\n",
        encoding="utf-8",
    )


class TestCheckSkills(unittest.TestCase):
    def test_real_repo_passes_cleanly(self) -> None:
        errors, skills = check_skills.check_repo(REPO_ROOT)
        self.assertEqual(errors, [])
        self.assertGreater(len(skills), 0)
        # Multiline YAML block description in modern-web-guidance must parse to real text, not "|"
        self.assertGreater(skills["modern-web-guidance"]["description_chars"], 100)

    def test_parses_multiline_yaml_descriptions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_minimal_repo(
                root,
                skill_md=(
                    "---\n"
                    "name: sample\n"
                    "description: |\n"
                    "  First line of description.\n"
                    "  Second line of description.\n"
                    "---\n"
                    "\n# Sample\n"
                ),
            )
            errors, skills = check_skills.check_repo(root)
            self.assertEqual(errors, [])
            self.assertEqual(
                skills["sample"]["description_chars"],
                len("First line of description.\nSecond line of description."),
            )

    def test_rejects_empty_block_description_and_bad_boolean(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_minimal_repo(
                root,
                skill_md=(
                    "---\n"
                    "name: sample\n"
                    "description: |\n"
                    "disable-model-invocation: yes\n"
                    "---\n"
                ),
            )
            errors, _ = check_skills.check_repo(root)
            self.assertTrue(any("missing frontmatter description" in e for e in errors), errors)
            self.assertTrue(any("disable-model-invocation must be true or false" in e for e in errors), errors)

    def test_catches_broken_link_in_nested_skill_reference(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_minimal_repo(
                root,
                skill_md="---\nname: sample\ndescription: Clean skill.\n---\nSee [ref](./references/guide.md).\n",
                extra_files={
                    "skills/engineering/sample/references/guide.md": "Broken [target](./missing.md).\n"
                },
            )
            errors, _ = check_skills.check_repo(root)
            self.assertTrue(any("broken relative link './missing.md'" in e for e in errors), errors)

    def test_catches_invalid_upstream_and_sha_in_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_minimal_repo(
                root,
                skill_md="---\nname: sample\ndescription: Clean skill.\n---\n",
                upstream_key="missing-upstream",
                synced_sha="not-a-sha",
                scanned_sha="1234",
            )
            errors, _ = check_skills.check_repo(root)
            self.assertTrue(any("unknown upstream 'missing-upstream'" in e for e in errors), errors)
            self.assertTrue(any("invalid last_synced_sha" in e for e in errors), errors)
            self.assertTrue(any("invalid last_scanned_sha" in e for e in errors), errors)

    def test_validates_repo_local_skills_frontmatter_and_links(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_minimal_repo(
                root,
                skill_md="---\nname: sample\ndescription: Clean skill.\n---\n",
                extra_files={
                    ".agents/skills/local-tool/SKILL.md": (
                        "---\n"
                        "name: wrong-name\n"
                        "description: Local maintenance skill.\n"
                        "---\n"
                        "See [missing](./does-not-exist.md).\n"
                    )
                },
            )
            errors, _ = check_skills.check_repo(root)
            self.assertTrue(
                any(".agents/skills/local-tool/SKILL.md: frontmatter name 'wrong-name' != directory 'local-tool'" in e for e in errors),
                errors,
            )
            self.assertTrue(
                any(".agents/skills/local-tool/SKILL.md: broken relative link './does-not-exist.md'" in e for e in errors),
                errors,
            )


class TestCheckUpstreamsCli(unittest.TestCase):
    def test_accepts_bump_and_discovery_with_all_flag(self) -> None:
        self.assertEqual(check_upstreams.parse_args(["--bump"]).bump, "--all")
        self.assertEqual(check_upstreams.parse_args(["--bump", "--all"]).bump, "--all")
        self.assertEqual(check_upstreams.parse_args(["--bump", "all"]).bump, "--all")
        self.assertEqual(check_upstreams.parse_args(["--bump", "code-review"]).bump, "code-review")

        self.assertEqual(check_upstreams.parse_args(["--bump-discovery"]).bump_discovery, "--all")
        self.assertEqual(check_upstreams.parse_args(["--bump-discovery", "--all"]).bump_discovery, "--all")
        self.assertEqual(check_upstreams.parse_args(["--bump-discovery", "mattpocock"]).bump_discovery, "mattpocock")

        skip_args = check_upstreams.parse_args(["--skip", "prototype", "--reason", "not applicable"])
        self.assertEqual(skip_args.skip, "prototype")
        self.assertEqual(skip_args.reason, "not applicable")

    def test_rejects_invalid_flag_combinations(self) -> None:
        bad_invocations = [
            ["--all"],
            ["--bump", "code-review", "--all"],
            ["--bump-discovery", "mattpocock", "--all"],
            ["--skip", "prototype"],
            ["--bump", "--diff", "code-review"],
        ]
        for argv in bad_invocations:
            with self.subTest(argv=argv):
                proc = subprocess.run(
                    [sys.executable, str(SCRIPTS_DIR / "check-upstreams.py"), *argv],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 2, proc.stderr)


class TestUnslopGate(unittest.TestCase):
    def test_clean_text_passes_and_em_dash_fails(self) -> None:
        clean = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "en"],
            input="Plain English sentence without AI typography.\n",
            capture_output=True,
            text=True,
        )
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertIn("gate: ok", clean.stdout)

        dirty = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "en"],
            input="This sentence uses an em dash — which fails the gate.\n",
            capture_output=True,
            text=True,
        )
        self.assertEqual(dirty.returncode, 1, dirty.stdout + dirty.stderr)

    def test_zh_fix_normalizes_punctuation_and_spacing(self) -> None:
        fixed = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "zh", "--fix"],
            input="这里有Python代码,需要空格.\n",
            capture_output=True,
            text=True,
        )
        self.assertEqual(fixed.returncode, 0, fixed.stderr)
        self.assertEqual(fixed.stdout, "这里有 Python 代码，需要空格。\n")


if __name__ == "__main__":
    unittest.main()
