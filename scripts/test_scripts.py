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
LINK_SCRIPT = SCRIPTS_DIR / "link-skills.sh"
GATE_SCRIPT = REPO_ROOT / "skills" / "productivity" / "unslop" / "scripts" / "gate.py"
COMPARE_SCRIPT = REPO_ROOT / "skills" / "frontend" / "ui-polish" / "scripts" / "build-compare.py"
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

    def test_enforces_always_on_and_local_size_budgets_and_unused_upstreams(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            # 7 model-invoked skills exceed MAX_MODEL_INVOKED_SKILLS (6),
            # plus an oversized local-original skill and an unused upstream entry.
            skills_manifest: dict[str, dict[str, object]] = {}
            readme_lines = ["# Test\n\n### Model-invoked\n"]
            bucket_lines = ["# Engineering\n\n## Model-invoked\n"]
            for i in range(7):
                name = f"s{i}"
                skill_dir = root / "skills" / "engineering" / name
                skill_dir.mkdir(parents=True, exist_ok=True)
                body = ("x" * (check_skills.MAX_LOCAL_SKILL_BYTES + 100)) if i == 0 else "short"
                (skill_dir / "SKILL.md").write_text(
                    f"---\nname: {name}\ndescription: {'d' * 300}\n---\n\n{body}\n",
                    encoding="utf-8",
                )
                skills_manifest[name] = {
                    "local_path": f"skills/engineering/{name}",
                    "invocation": "model",
                    "relationship": "local-original",
                    "sources": [],
                }
                readme_lines.append(f"- [{name}](./skills/engineering/{name}/SKILL.md)\n")
                bucket_lines.append(f"- [{name}](./{name}/SKILL.md)\n")

            manifest = {
                "upstreams": {
                    "orphan": {
                        "repo": "https://example.com/orphan.git",
                        "branch": "main",
                        "last_scanned_sha": VALID_SHA,
                    }
                },
                "skills": skills_manifest,
            }
            (root / "upstreams.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            (root / "README.md").write_text("".join(readme_lines), encoding="utf-8")
            (root / "skills" / "engineering" / "README.md").write_text(
                "".join(bucket_lines), encoding="utf-8"
            )

            errors, _ = check_skills.check_repo(root)
            self.assertTrue(any("exceed cap" in e and "model-invoked skills" in e for e in errors), errors)
            self.assertTrue(any("total model-invoked description length" in e for e in errors), errors)
            self.assertTrue(any("local skill size" in e and "exceeds budget" in e for e in errors), errors)
            self.assertTrue(any("unused upstream 'orphan'" in e for e in errors), errors)

    def test_validates_optional_english_readme_parity_and_links(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_minimal_repo(
                root,
                skill_md="---\nname: sample\ndescription: Clean skill.\n---\n",
                extra_files={
                    "README.en.md": (
                        "# Test EN\n\n"
                        "### User-invoked\n\n"
                        "- [sample](./skills/engineering/sample/SKILL.md)\n"
                        "- [broken](./MISSING.md)\n"
                    )
                },
            )
            errors, _ = check_skills.check_repo(root)
            self.assertTrue(
                any("README.en.md: 'sample' is under 'user', expected 'model'" in e for e in errors),
                errors,
            )
            self.assertTrue(
                any("README.en.md: broken relative link './MISSING.md'" in e for e in errors),
                errors,
            )

    def test_catches_drifted_readme_skill_counts(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_minimal_repo(
                root,
                skill_md="---\nname: sample\ndescription: Clean skill.\n---\n",
            )
            (root / "README.md").write_text(
                "共 9 个公开技能，2 个高频基础技能，其余 7 个专项工作流。\n"
                "- [`engineering`](./skills/engineering/README.md)（3）\n\n"
                "## 技能列表（共 9 个）\n\n"
                "### 自动触发（Model-invoked，2 个）\n\n"
                "- [sample](./skills/engineering/sample/SKILL.md)\n\n"
                "### 显式调用（User-invoked，7 个）\n",
                encoding="utf-8",
            )
            (root / "README.en.md").write_text(
                "Personal curated collection of 9 AI agent skills. "
                "2 high-frequency skills remain model-invoked; the other 7 specialized workflows.\n"
                "- [`engineering`](./skills/engineering/README.md) (3)\n\n"
                "## Skills catalog (9 total)\n\n"
                "### Model-invoked (2 skills)\n\n"
                "- [sample](./skills/engineering/sample/SKILL.md)\n\n"
                "### User-invoked (7 skills)\n",
                encoding="utf-8",
            )
            errors, _ = check_skills.check_repo(root)
            for expected_fragment in (
                "README.md: total count is 9, expected 1",
                "README.md: catalog heading total count is 9, expected 1",
                "README.md: model-invoked count is 2, expected 1",
                "README.md: model-invoked heading count is 2, expected 1",
                "README.md: user-invoked count is 7, expected 0",
                "README.md: user-invoked heading count is 7, expected 0",
                "README.md: bucket 'engineering' count is 3, expected 1",
                "README.en.md: total count is 9, expected 1",
                "README.en.md: catalog heading total count is 9, expected 1",
                "README.en.md: model-invoked count is 2, expected 1",
                "README.en.md: model-invoked heading count is 2, expected 1",
                "README.en.md: user-invoked count is 7, expected 0",
                "README.en.md: user-invoked heading count is 7, expected 0",
                "README.en.md: bucket 'engineering' count is 3, expected 1",
            ):
                self.assertTrue(
                    any(expected_fragment in e for e in errors),
                    f"Missing '{expected_fragment}' in {errors}",
                )


class TestCheckUpstreamsCli(unittest.TestCase):
    def test_accepts_bump_and_discovery_with_all_flag(self) -> None:
        self.assertEqual(check_upstreams.parse_args(["--bump"]).bump, "--all")
        self.assertEqual(check_upstreams.parse_args(["--bump", "--all"]).bump, "--all")
        self.assertEqual(check_upstreams.parse_args(["--bump", "all"]).bump, "--all")
        self.assertEqual(check_upstreams.parse_args(["--bump", "prototype"]).bump, "prototype")

        self.assertEqual(check_upstreams.parse_args(["--bump-discovery"]).bump_discovery, "--all")
        self.assertEqual(check_upstreams.parse_args(["--bump-discovery", "--all"]).bump_discovery, "--all")
        self.assertEqual(check_upstreams.parse_args(["--bump-discovery", "emilkowalski"]).bump_discovery, "emilkowalski")

        skip_args = check_upstreams.parse_args(["--skip", "prototype", "--reason", "not applicable"])
        self.assertEqual(skip_args.skip, "prototype")
        self.assertEqual(skip_args.reason, "not applicable")

    def test_rejects_invalid_flag_combinations(self) -> None:
        bad_invocations = [
            ["--all"],
            ["--bump", "prototype", "--all"],
            ["--bump-discovery", "emilkowalski", "--all"],
            ["--skip", "prototype"],
            ["--bump", "--diff", "prototype"],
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

    def test_zh_heading_and_body_smells_warn_without_gate_ok(self) -> None:
        doc = (
            "# 为什么拆成三个独立系统，而不是一个大平台\n"
            "## 四档可裁剪交付版本，告别伪单机全栈\n"
            "## 先拆轨止血，再补后台与扩展\n"
            "## 新旧系统怎么平滑切换，不搞一刀切\n"
            "## 每份核心数据只归一个主人，绝不双写\n"
            "## 不是功能叠加，而是架构重塑\n\n"
            "随着业务的发展，值得注意的是我们需要赋能研发团队，形成业务闭环并打造护城河。\n"
            "由此可见，也就是说这套方案能驱动增长飞轮。\n"
        )
        warn_run = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "zh"],
            input=doc,
            capture_output=True,
            text=True,
        )
        self.assertEqual(warn_run.returncode, 0, warn_run.stdout + warn_run.stderr)
        self.assertNotIn("gate: ok", warn_run.stdout)
        self.assertIn("gate: warn (0 errors,", warn_run.stdout)
        for token in (
            "[warn:zh-heading-contrast]",
            "[warn:zh-heading-hype]",
            "[warn:zh-heading-slogan]",
            "[warn:zh-body-cliche]",
            "不是功能叠加，而是",
            "告别",
            "止血",
            "不搞一刀切",
            "绝不",
            "随着业务的发展",
            "值得注意的是",
            "赋能",
            "闭环",
            "护城河",
            "由此可见",
            "也就是说",
            "增长飞轮",
        ):
            self.assertIn(token, warn_run.stdout)

        strict_run = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "zh", "--strict"],
            input=doc,
            capture_output=True,
            text=True,
        )
        self.assertEqual(strict_run.returncode, 1, strict_run.stdout + strict_run.stderr)
        self.assertIn("gate: warn (0 errors,", strict_run.stdout)

    def test_zh_verbal_tics_and_dictionary_calques_warn_without_false_positives(self) -> None:
        sloppy = (
            "# 改造计划\n\n"
            "我先准备几个夹具，先干跑一遍再做烟测，不靠猜。\n"
            "第一阶段先砍一刀，有问题再补一刀，我会稳稳地接住你的反馈，不躲、不藏。\n"
        )
        res = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "zh"],
            input=sloppy,
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("gate: warn (0 errors,", res.stdout)
        for token in (
            "[warn:zh-body-calque]",
            "[warn:zh-body-tic]",
            "夹具",
            "干跑",
            "烟测",
            "不靠猜",
            "砍一刀",
            "补一刀",
            "稳稳地接住",
            "不躲、不藏",
        ):
            self.assertIn(token, res.stdout)

        clean = (
            "# 改造计划\n\n"
            "我先准备 pytest fixture 与测试数据，先试运行一遍再跑冒烟测试。\n"
            "第一阶段先删掉旧接口，有问题再补边界校验；日志里的“夹具”与 `干跑` 仅作原样引用。\n"
        )
        clean_res = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "zh"],
            input=clean,
            capture_output=True,
            text=True,
        )
        self.assertEqual(clean_res.returncode, 0, clean_res.stdout + clean_res.stderr)
        self.assertEqual(clean_res.stdout.strip(), "gate: ok")

    def test_zh_clean_engineering_doc_and_exemptions_have_zero_false_positives(self) -> None:
        doc = (
            "# 总体架构与系统边界\n\n"
            "系统拆分为交易、结算与后台三个独立服务，各服务只写自有数据库。\n\n"
            "## 四档交付版本与节点拆分\n\n"
            "电机模块支持闭环控制与 PID 调节，延迟上限为 20 ms。\n"
            "评审纪要原话为“赋能业务闭环并告别伪单机”，此处保留原句供核对。\n"
            "外部资料参考《一文读懂架构拆分》与 `赋能` 字段定义。\n\n"
            "> 引述旧方案：值得注意的是，随着业务的发展，我们需要形成闭环并打造护城河。\n\n"
            "```mermaid\n"
            "flowchart LR\n"
            "  A[旧系统] --> B[告别单机]\n"
            "```\n\n"
            "```python\n"
            "# 值得注意的是：这里是代码注释里的赋能与飞轮\n"
            "note = '一文读懂'\n"
            "```\n"
        )
        res = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "zh"],
            input=doc,
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stdout.strip(), "gate: ok")

    def test_en_smells_warn_while_quotes_and_contractions_behave_correctly(self) -> None:
        sloppy = (
            "# Why microservices, not a monolith\n"
            "## Say goodbye to brittle deploys\n\n"
            "It's worth noting that we delve into the flywheel here.\n"
        )
        res = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "en"],
            input=sloppy,
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertNotIn("gate: ok", res.stdout)
        self.assertIn("[warn:en-heading-contrast]", res.stdout)
        self.assertIn("[warn:en-heading-hype]", res.stdout)
        self.assertIn("[warn:en-body-cliche]", res.stdout)
        self.assertIn("It's worth noting", res.stdout)

        clean = (
            "# System boundaries\n\n"
            "The worker's queue holds 100 jobs and retries after timeout.\n"
            "The memo used the words \"flywheel\" and 'delve into' as examples.\n\n"
            "> In today's fast-paced world, it is worth noting the paradigm shift.\n"
        )
        clean_res = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "en"],
            input=clean,
            capture_output=True,
            text=True,
        )
        self.assertEqual(clean_res.returncode, 0, clean_res.stdout + clean_res.stderr)
        self.assertEqual(clean_res.stdout.strip(), "gate: ok")

    def test_hard_error_plus_warning_exits_one_with_fail_summary(self) -> None:
        mixed = "## 告别伪单机\n\n这里有Python代码。\n"
        res = subprocess.run(
            [sys.executable, str(GATE_SCRIPT), "--lang", "zh"],
            input=mixed,
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("[zh-missing-space]", res.stdout)
        self.assertIn("[warn:zh-heading-hype]", res.stdout)
        self.assertIn("gate: fail (2 error(s), 1 warning(s))", res.stdout)


class TestBuildCompare(unittest.TestCase):
    PNG_1X1 = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
        b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )

    def test_pairs_subdirs_flat_files_viewports_and_escapes_notes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            run_dir = Path(td) / "run-1"
            (run_dir / "before").mkdir(parents=True)
            (run_dir / "after").mkdir(parents=True)
            (run_dir / "before" / "dashboard-1440.png").write_bytes(self.PNG_1X1)
            (run_dir / "after" / "dashboard-1440.png").write_bytes(self.PNG_1X1)
            (run_dir / "dashboard-390-before.png").write_bytes(self.PNG_1X1)
            (run_dir / "dashboard-390-after.png").write_bytes(self.PNG_1X1)
            (run_dir / "before" / "only-before-390.png").write_bytes(self.PNG_1X1)
            (run_dir / "notes.json").write_text(
                json.dumps(
                    {
                        "dashboard-1440": {
                            "title": "Dashboard <script>alert(1)</script>",
                            "note": "Removed <b>redundant</b> helper text",
                        }
                    }
                ),
                encoding="utf-8",
            )

            res = subprocess.run(
                [sys.executable, str(COMPARE_SCRIPT), str(run_dir), "--title", "UI <Audit>"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("2 paired, 1 single-sided", res.stdout)

            out_html = (run_dir / "compare.html").read_text(encoding="utf-8")
            self.assertIn("UI &lt;Audit&gt;", out_html)
            self.assertIn("Dashboard &lt;script&gt;alert(1)&lt;/script&gt;", out_html)
            self.assertNotIn("<script>alert(1)</script>", out_html)
            self.assertIn("before/dashboard-1440.png", out_html)
            self.assertIn("after/dashboard-1440.png", out_html)
            self.assertIn("dashboard-390-before.png", out_html)
            self.assertIn("Before (only)", out_html)
            self.assertIn('data-vp="1440"', out_html)
            self.assertIn('data-vp="390"', out_html)

    def test_embed_and_external_output_path(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            run_dir = root / "shots"
            run_dir.mkdir()
            (run_dir / "card.before.png").write_bytes(self.PNG_1X1)
            (run_dir / "card.after.png").write_bytes(self.PNG_1X1)

            rel_out = root / "reports" / "out.html"
            res_rel = subprocess.run(
                [sys.executable, str(COMPARE_SCRIPT), str(run_dir), "--out", str(rel_out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_rel.returncode, 0, res_rel.stdout + res_rel.stderr)
            self.assertIn("../shots/card.before.png", rel_out.read_text(encoding="utf-8"))

            embed_out = root / "embedded.html"
            res_embed = subprocess.run(
                [sys.executable, str(COMPARE_SCRIPT), str(run_dir), "--out", str(embed_out), "--embed"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_embed.returncode, 0, res_embed.stdout + res_embed.stderr)
            self.assertIn("data:image/png;base64,", embed_out.read_text(encoding="utf-8"))

    def test_fails_closed_on_missing_or_empty_dir(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            empty_dir = Path(td) / "empty"
            empty_dir.mkdir()
            res_empty = subprocess.run(
                [sys.executable, str(COMPARE_SCRIPT), str(empty_dir)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_empty.returncode, 1)

            res_missing = subprocess.run(
                [sys.executable, str(COMPARE_SCRIPT), str(Path(td) / "nope")],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_missing.returncode, 1)


class TestLinkSkills(unittest.TestCase):
    def test_links_published_skills_and_prunes_ds_store_and_stale_repo_links(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            dest = Path(td) / "dest"
            dest.mkdir()
            build_minimal_repo(
                root,
                skill_md="---\nname: sample\ndescription: Clean skill.\n---\n",
                extra_files={
                    ".agents/skills/local-only/SKILL.md": (
                        "---\nname: local-only\ndescription: Repo local.\n---\n"
                    ),
                    "skills/engineering/retired/README.md": "# Retired\n",
                },
            )
            # Pre-populate .DS_Store, a broken repo symlink, a live-but-retired repo symlink,
            # a broken external symlink, a valid external skill, and a directory shadowing 'sample'.
            (dest / ".DS_Store").write_bytes(b"junk")
            (dest / "deleted-skill").symlink_to(root / "skills" / "engineering" / "deleted-skill")
            (dest / "retired").symlink_to(root / "skills" / "engineering" / "retired")
            (dest / "broken-ext").symlink_to(Path(td) / "does-not-exist")
            ext_skill = Path(td) / "third-party-skill"
            ext_skill.mkdir()
            (dest / "third-party").symlink_to(ext_skill)
            (dest / "sample").mkdir()
            (dest / "sample" / "stale.txt").write_text("old copy", encoding="utf-8")

            res = subprocess.run(
                ["bash", str(LINK_SCRIPT), "--repo", str(root), "--dest", str(dest), "--clean"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertFalse((dest / ".DS_Store").exists())
            self.assertFalse((dest / "deleted-skill").is_symlink())
            self.assertFalse((dest / "retired").is_symlink())
            self.assertFalse((dest / "broken-ext").is_symlink())
            self.assertFalse((dest / "local-only").exists())
            self.assertTrue((dest / "sample").is_symlink())
            self.assertEqual(
                (dest / "sample").resolve(),
                (root / "skills" / "engineering" / "sample").resolve(),
            )
            self.assertTrue((dest / "third-party").is_symlink())
            self.assertIn("1 linked, 4 pruned, 0 broken, 1 external (third-party)", res.stdout)

    def test_clean_dest_reports_clean_and_rejects_symlink_dest(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            dest = Path(td) / "dest"
            build_minimal_repo(
                root,
                skill_md="---\nname: sample\ndescription: Clean skill.\n---\n",
            )

            res = subprocess.run(
                ["bash", str(LINK_SCRIPT), "--repo", str(root), "--dest", str(dest)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("1 linked, 0 pruned, 0 broken (clean)", res.stdout)

            sym_dest = Path(td) / "sym-dest"
            sym_dest.symlink_to(dest)
            bad = subprocess.run(
                ["bash", str(LINK_SCRIPT), "--repo", str(root), "--dest", str(sym_dest)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(bad.returncode, 1)
            self.assertIn("is itself a symlink", bad.stderr)

    def test_fails_fast_when_repo_check_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            dest = Path(td) / "dest"
            build_minimal_repo(
                root,
                skill_md="---\nname: wrong-name\ndescription: Broken.\n---\n",
            )
            (root / "scripts").mkdir(parents=True)
            (root / "scripts" / "check-skills.py").write_text(
                (SCRIPTS_DIR / "check-skills.py").read_text(encoding="utf-8"),
                encoding="utf-8",
            )

            res = subprocess.run(
                ["bash", str(LINK_SCRIPT), "--repo", str(root), "--dest", str(dest)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 1)
            self.assertFalse(dest.exists())


if __name__ == "__main__":
    unittest.main()
