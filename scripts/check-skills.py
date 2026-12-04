#!/usr/bin/env python3
"""Validate puquan-skills repository invariants.

Checks:
1. Published skill layout (skills/<bucket>/<name>/SKILL.md), unique names, and valid frontmatter.
2. Exact registration parity across disk, upstreams.json, top-level README.md, and bucket READMEs
   (including model-invoked vs. user-invoked classification).
3. All relative Markdown links inside published SKILL.md files resolve on disk.
4. Repo-only .agents/skills/ entries never leak into published manifests or catalogs.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPO_ROOT / "skills"
LOCAL_SKILLS_ROOT = REPO_ROOT / ".agents" / "skills"
UPSTREAMS_PATH = REPO_ROOT / "upstreams.json"
ROOT_README_PATH = REPO_ROOT / "README.md"

LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
CODE_FENCE_RE = re.compile(r"^\s*```")


def parse_frontmatter(skill_md: Path) -> tuple[dict[str, str], list[str]]:
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, [f"{skill_md.relative_to(REPO_ROOT)}: missing YAML frontmatter"]
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, [f"{skill_md.relative_to(REPO_ROOT)}: unterminated YAML frontmatter"]

    fields: dict[str, str] = {}
    for line in lines[1:end_idx]:
        if ":" not in line or line.startswith((" ", "\t")):
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields, []


def strip_fenced_code(text: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if CODE_FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def parse_readme_sections(readme_path: Path, link_prefix: str) -> dict[str, str]:
    """Return {skill_rel_target: 'model' | 'user' | 'unknown'} for SKILL.md links in a README."""
    section = "unknown"
    found: dict[str, str] = {}
    for line in readme_path.read_text(encoding="utf-8").splitlines():
        lower = line.strip().lower()
        if lower.startswith("##") and "model-invoked" in lower:
            section = "model"
        elif lower.startswith("##") and "user-invoked" in lower:
            section = "user"
        elif lower.startswith("## "):
            section = "unknown"

        for match in LINK_RE.finditer(line):
            target = match.group(1).split("#", 1)[0].strip()
            if target.startswith(link_prefix) and target.endswith("/SKILL.md"):
                found[target] = section
    return found


def check_repo() -> tuple[list[str], int, int]:
    errors: list[str] = []

    # 1. Discover published skills and verify layout
    skills: dict[str, dict[str, str]] = {}
    for skill_md in sorted(SKILLS_ROOT.rglob("SKILL.md")):
        rel = skill_md.relative_to(SKILLS_ROOT)
        if len(rel.parts) != 3:
            errors.append(
                f"skills/{rel.as_posix()}: expected skills/<bucket>/<name>/SKILL.md"
            )
            continue
        bucket, name, _ = rel.parts
        if name in skills:
            errors.append(
                f"duplicate skill name '{name}' in '{skills[name]['bucket']}' and '{bucket}'"
            )
            continue

        fm, fm_errors = parse_frontmatter(skill_md)
        errors.extend(fm_errors)
        fm_name = fm.get("name", "")
        if fm_name != name:
            errors.append(
                f"skills/{rel.as_posix()}: frontmatter name '{fm_name}' != directory '{name}'"
            )
        if not fm.get("description"):
            errors.append(f"skills/{rel.as_posix()}: missing frontmatter description")

        invocation = (
            "user"
            if fm.get("disable-model-invocation", "").lower() == "true"
            else "model"
        )
        skills[name] = {
            "bucket": bucket,
            "local_path": f"skills/{bucket}/{name}",
            "invocation": invocation,
            "skill_md": str(skill_md),
        }

    # Check repo-only skills do not leak into published skills or upstreams.json
    local_only_names = (
        {p.parent.name for p in LOCAL_SKILLS_ROOT.rglob("SKILL.md")}
        if LOCAL_SKILLS_ROOT.exists()
        else set()
    )

    # 2. Check upstreams.json
    manifest = json.loads(UPSTREAMS_PATH.read_text(encoding="utf-8"))
    manifest_skills: dict[str, dict] = manifest.get("skills", {})

    for name, info in sorted(skills.items()):
        if name not in manifest_skills:
            errors.append(f"upstreams.json: missing published skill '{name}'")
            continue
        entry = manifest_skills[name]
        if entry.get("local_path") != info["local_path"]:
            errors.append(
                f"upstreams.json: '{name}' local_path is '{entry.get('local_path')}', "
                f"expected '{info['local_path']}'"
            )
        if entry.get("invocation") != info["invocation"]:
            errors.append(
                f"upstreams.json: '{name}' invocation is '{entry.get('invocation')}', "
                f"expected '{info['invocation']}'"
            )

    for name in sorted(manifest_skills):
        if name in local_only_names:
            errors.append(
                f"upstreams.json: repo-only skill '{name}' from .agents/skills/ must not be published"
            )
        elif name not in skills:
            errors.append(f"upstreams.json: stale entry '{name}' has no SKILL.md under skills/")

    # 3. Check top-level README.md
    root_links = parse_readme_sections(ROOT_README_PATH, "./skills/")
    expected_root_links = {
        f"./{info['local_path']}/SKILL.md": (name, info["invocation"])
        for name, info in skills.items()
    }
    for target, (name, expected_inv) in sorted(expected_root_links.items()):
        if target not in root_links:
            errors.append(f"README.md: missing link '{target}' for skill '{name}'")
        elif root_links[target] != expected_inv:
            errors.append(
                f"README.md: '{name}' is under '{root_links[target]}', expected '{expected_inv}'"
            )
    for target in sorted(root_links):
        if target not in expected_root_links:
            errors.append(f"README.md: stale skill link '{target}'")

    # 4. Check each bucket README.md
    buckets = sorted({info["bucket"] for info in skills.values()})
    for bucket in buckets:
        bucket_readme = SKILLS_ROOT / bucket / "README.md"
        if not bucket_readme.exists():
            errors.append(f"skills/{bucket}/README.md: missing bucket README")
            continue
        bucket_links = parse_readme_sections(bucket_readme, "./")
        expected_bucket_links = {
            f"./{name}/SKILL.md": (name, info["invocation"])
            for name, info in skills.items()
            if info["bucket"] == bucket
        }
        for target, (name, expected_inv) in sorted(expected_bucket_links.items()):
            if target not in bucket_links:
                errors.append(
                    f"skills/{bucket}/README.md: missing link '{target}' for skill '{name}'"
                )
            elif bucket_links[target] != expected_inv:
                errors.append(
                    f"skills/{bucket}/README.md: '{name}' is under '{bucket_links[target]}', "
                    f"expected '{expected_inv}'"
                )
        for target in sorted(bucket_links):
            if target not in expected_bucket_links:
                errors.append(f"skills/{bucket}/README.md: stale skill link '{target}'")

    # 5. Check relative links inside every published SKILL.md
    for name, info in sorted(skills.items()):
        skill_md = Path(info["skill_md"])
        body = strip_fenced_code(skill_md.read_text(encoding="utf-8"))
        for match in LINK_RE.finditer(body):
            raw_target = match.group(1).strip()
            if not raw_target or raw_target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            target_path = raw_target.split("#", 1)[0]
            if not target_path:
                continue
            resolved = (skill_md.parent / target_path).resolve()
            if not resolved.exists():
                errors.append(
                    f"{skill_md.relative_to(REPO_ROOT)}: broken relative link '{raw_target}'"
                )

    model_count = sum(1 for info in skills.values() if info["invocation"] == "model")
    user_count = sum(1 for info in skills.values() if info["invocation"] == "user")
    return errors, model_count, user_count


def main() -> int:
    errors, model_count, user_count = check_repo()
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"check-skills: FAILED ({len(errors)} issue(s))", file=sys.stderr)
        return 1
    total = model_count + user_count
    print(
        f"check-skills: OK ({total} skills: {model_count} model-invoked, {user_count} user-invoked)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
