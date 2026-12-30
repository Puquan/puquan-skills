#!/usr/bin/env python3
"""Validate puquan-skills repository invariants.

Checks:
1. Published skill layout (skills/<bucket>/<name>/SKILL.md), unique names, and valid frontmatter
   (including YAML multiline block scalars and boolean disable-model-invocation values).
2. Exact registration parity across disk, upstreams.json, top-level README.md, and bucket READMEs
   (including model-invoked vs. user-invoked classification).
3. upstreams.json referential integrity (upstream keys, non-empty source paths, 40-char git SHAs).
4. All relative Markdown links inside published skill docs and READMEs resolve on disk.
5. Repo-only .agents/skills/ entries never leak into published manifests or catalogs.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]

# Mechanical anti-rot budgets (enforced on every check-skills run)
MAX_MODEL_INVOKED_SKILLS = 6
MAX_ALWAYS_ON_DESC_CHARS = 1800
MAX_LOCAL_SKILL_BYTES = 19000
LOCAL_RELATIONSHIPS = {"local-original", "diverged-local"}

LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
CODE_FENCE_RE = re.compile(r"^\s*```")
SHA40_RE = re.compile(r"^[0-9a-fA-F]{40}$")
BLOCK_SCALARS = {"|", "|-", "|+", ">", ">-", ">+"}


def parse_frontmatter(skill_md: Path, repo_root: Path = REPO_ROOT) -> tuple[dict[str, str], list[str]]:
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    rel = skill_md.relative_to(repo_root)
    if not lines or lines[0].strip() != "---":
        return {}, [f"{rel}: missing YAML frontmatter"]
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, [f"{rel}: unterminated YAML frontmatter"]

    fields: dict[str, str] = {}
    fm_lines = lines[1:end_idx]
    idx = 0
    while idx < len(fm_lines):
        line = fm_lines[idx]
        if not line.strip() or line.lstrip().startswith("#") or line.startswith((" ", "\t")):
            idx += 1
            continue
        if ":" not in line:
            idx += 1
            continue
        key, raw_value = line.split(":", 1)
        key = key.strip()
        value = raw_value.strip()

        if value in BLOCK_SCALARS:
            block_lines: list[str] = []
            idx += 1
            while idx < len(fm_lines):
                nxt = fm_lines[idx]
                if nxt == "" or nxt.startswith((" ", "\t")):
                    block_lines.append(nxt.strip())
                    idx += 1
                else:
                    break
            joiner = " " if value.startswith(">") else "\n"
            fields[key] = joiner.join(ln for ln in block_lines if ln).strip()
            continue

        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        fields[key] = value
        idx += 1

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


def check_relative_links(md_path: Path, repo_root: Path) -> list[str]:
    errors: list[str] = []
    body = strip_fenced_code(md_path.read_text(encoding="utf-8"))
    for match in LINK_RE.finditer(body):
        raw_target = match.group(1).strip()
        if not raw_target or raw_target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        target_path = raw_target.split("#", 1)[0]
        if not target_path:
            continue
        resolved = (md_path.parent / target_path).resolve()
        if not resolved.exists():
            errors.append(
                f"{md_path.relative_to(repo_root)}: broken relative link '{raw_target}'"
            )
    return errors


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


def check_readme_counts(readme_path: Path, skills: dict[str, dict[str, object]]) -> list[str]:
    """Verify explicit total, invocation, and per-bucket skill counts in a top-level README."""
    errors: list[str] = []
    label = readme_path.name
    text = readme_path.read_text(encoding="utf-8")
    total = len(skills)
    model_count = sum(1 for info in skills.values() if info["invocation"] == "model")
    user_count = total - model_count
    bucket_counts: dict[str, int] = {}
    for info in skills.values():
        b = str(info["bucket"])
        bucket_counts[b] = bucket_counts.get(b, 0) + 1

    count_patterns: list[tuple[str, str, int]] = [
        ("total", r"(?:共\s*(\d+)\s*个公开技能|collection of (\d+) AI agent skills)", total),
        ("catalog heading total", r"^##\s+.*?(?:共\s*(\d+)\s*个|\((\d+)\s+total\))", total),
        ("model-invoked", r"(?:(\d+)\s*个高频基础技能|(\d+)\s+high-frequency skills)", model_count),
        ("model-invoked heading", r"^###\s+.*?model-invoked.*?(\d+)", model_count),
        ("user-invoked", r"(?:其余\s*(\d+)\s*个专项工作流|other\s+(\d+)\s+specialized workflows)", user_count),
        ("user-invoked heading", r"^###\s+.*?user-invoked.*?(\d+)", user_count),
    ]
    for kind, pattern, expected in count_patterns:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE | re.MULTILINE):
            num = int(next(g for g in match.groups() if g is not None))
            if num != expected:
                errors.append(
                    f"{label}: {kind} count is {num}, expected {expected}"
                )

    bucket_re = re.compile(r"\[`?([a-z0-9-]+)`?\]\(\./skills/\1/README\.md\)\s*[（(](\d+)[）)]")
    for match in bucket_re.finditer(text):
        bucket, num = match.group(1), int(match.group(2))
        expected = bucket_counts.get(bucket, 0)
        if num != expected:
            errors.append(
                f"{label}: bucket '{bucket}' count is {num}, expected {expected}"
            )

    return errors


def check_repo(repo_root: Path = REPO_ROOT) -> tuple[list[str], dict[str, dict[str, object]]]:
    errors: list[str] = []
    skills_root = repo_root / "skills"
    local_skills_root = repo_root / ".agents" / "skills"
    upstreams_path = repo_root / "upstreams.json"
    root_readme_path = repo_root / "README.md"

    # 1. Discover published skills and verify layout + frontmatter
    skills: dict[str, dict[str, object]] = {}
    for skill_md in sorted(skills_root.rglob("SKILL.md")):
        rel = skill_md.relative_to(skills_root)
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

        fm, fm_errors = parse_frontmatter(skill_md, repo_root)
        errors.extend(fm_errors)
        fm_name = fm.get("name", "")
        if fm_name != name:
            errors.append(
                f"skills/{rel.as_posix()}: frontmatter name '{fm_name}' != directory '{name}'"
            )
        desc = fm.get("description", "").strip()
        if not desc:
            errors.append(f"skills/{rel.as_posix()}: missing frontmatter description")

        dmi_raw = fm.get("disable-model-invocation", "")
        if dmi_raw and dmi_raw.lower() not in {"true", "false"}:
            errors.append(
                f"skills/{rel.as_posix()}: disable-model-invocation must be true or false (got '{dmi_raw}')"
            )

        invocation = "user" if dmi_raw.lower() == "true" else "model"
        skills[name] = {
            "bucket": bucket,
            "local_path": f"skills/{bucket}/{name}",
            "invocation": invocation,
            "skill_md": skill_md,
            "description_chars": len(desc),
            "bytes": skill_md.stat().st_size,
        }

    # Check repo-only skills under .agents/skills/ for valid layout, frontmatter, and relative links,
    # while ensuring they never leak into published skills or upstreams.json
    local_only_names: set[str] = set()
    if local_skills_root.exists():
        for local_skill_md in sorted(local_skills_root.rglob("SKILL.md")):
            rel = local_skill_md.relative_to(local_skills_root)
            if len(rel.parts) != 2:
                errors.append(
                    f".agents/skills/{rel.as_posix()}: expected .agents/skills/<name>/SKILL.md"
                )
                continue
            local_name = rel.parts[0]
            local_only_names.add(local_name)

            fm, fm_errors = parse_frontmatter(local_skill_md, repo_root)
            errors.extend(fm_errors)
            fm_name = fm.get("name", "")
            if fm_name != local_name:
                errors.append(
                    f".agents/skills/{rel.as_posix()}: frontmatter name '{fm_name}' != directory '{local_name}'"
                )
            if not fm.get("description", "").strip():
                errors.append(
                    f".agents/skills/{rel.as_posix()}: missing frontmatter description"
                )
            dmi_raw = fm.get("disable-model-invocation", "")
            if dmi_raw and dmi_raw.lower() not in {"true", "false"}:
                errors.append(
                    f".agents/skills/{rel.as_posix()}: disable-model-invocation must be true or false (got '{dmi_raw}')"
                )
            for md_path in sorted(local_skill_md.parent.rglob("*.md")):
                errors.extend(check_relative_links(md_path, repo_root))

    # 2. Check upstreams.json parity and schema integrity
    manifest = json.loads(upstreams_path.read_text(encoding="utf-8"))
    manifest_upstreams: dict[str, dict] = manifest.get("upstreams", {})
    manifest_skills: dict[str, dict] = manifest.get("skills", {})

    for ukey, uinfo in sorted(manifest_upstreams.items()):
        sha = uinfo.get("last_scanned_sha", "")
        if sha and not SHA40_RE.match(sha):
            errors.append(
                f"upstreams.json: upstream '{ukey}' has invalid last_scanned_sha '{sha}'"
            )

    referenced_upstreams: set[str] = set()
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
        relationship = entry.get("relationship", "")
        if relationship in LOCAL_RELATIONSHIPS and int(info["bytes"]) > MAX_LOCAL_SKILL_BYTES:
            errors.append(
                f"{info['local_path']}/SKILL.md: local skill size {info['bytes']} bytes exceeds "
                f"budget {MAX_LOCAL_SKILL_BYTES} bytes (prune prose or disclose to references/)"
            )
        for src in entry.get("sources", []):
            ukey = src.get("upstream", "")
            if ukey not in manifest_upstreams:
                errors.append(
                    f"upstreams.json: skill '{name}' references unknown upstream '{ukey}'"
                )
            else:
                referenced_upstreams.add(ukey)
            paths = src.get("paths", [])
            if not isinstance(paths, list) or not paths or not all(isinstance(p, str) and p for p in paths):
                errors.append(
                    f"upstreams.json: skill '{name}' source '{ukey}' must declare non-empty string paths"
                )
            sha = src.get("last_synced_sha", "")
            if not SHA40_RE.match(sha):
                errors.append(
                    f"upstreams.json: skill '{name}' source '{ukey}' has invalid last_synced_sha '{sha}'"
                )

    for ukey in sorted(manifest_upstreams):
        if ukey not in referenced_upstreams:
            errors.append(
                f"upstreams.json: unused upstream '{ukey}' is not referenced by any published skill"
            )

    # 2b. Mechanical always-on context budgets
    model_skills = [info for info in skills.values() if info["invocation"] == "model"]
    if len(model_skills) > MAX_MODEL_INVOKED_SKILLS:
        errors.append(
            f"always-on budget: {len(model_skills)} model-invoked skills exceed cap "
            f"{MAX_MODEL_INVOKED_SKILLS} (default specialized workflows to disable-model-invocation: true)"
        )
    always_on_chars = sum(int(info["description_chars"]) for info in model_skills)
    if always_on_chars > MAX_ALWAYS_ON_DESC_CHARS:
        errors.append(
            f"always-on budget: total model-invoked description length {always_on_chars} chars "
            f"exceeds cap {MAX_ALWAYS_ON_DESC_CHARS}"
        )

    for name in sorted(manifest_skills):
        if name in local_only_names:
            errors.append(
                f"upstreams.json: repo-only skill '{name}' from .agents/skills/ must not be published"
            )
        elif name not in skills:
            errors.append(f"upstreams.json: stale entry '{name}' has no SKILL.md under skills/")

    # 3. Check top-level README.md (and README.en.md when present) parity and relative links
    expected_root_links = {
        f"./{info['local_path']}/SKILL.md": (name, info["invocation"])
        for name, info in skills.items()
    }
    root_readmes = [root_readme_path]
    en_readme_path = repo_root / "README.en.md"
    if en_readme_path.exists():
        root_readmes.append(en_readme_path)
    for readme_path in root_readmes:
        readme_label = readme_path.name
        root_links = parse_readme_sections(readme_path, "./skills/")
        for target, (name, expected_inv) in sorted(expected_root_links.items()):
            if target not in root_links:
                errors.append(f"{readme_label}: missing link '{target}' for skill '{name}'")
            elif root_links[target] != expected_inv:
                errors.append(
                    f"{readme_label}: '{name}' is under '{root_links[target]}', expected '{expected_inv}'"
                )
        for target in sorted(root_links):
            if target not in expected_root_links:
                errors.append(f"{readme_label}: stale skill link '{target}'")
        errors.extend(check_readme_counts(readme_path, skills))
        errors.extend(check_relative_links(readme_path, repo_root))

    # 4. Check each bucket README.md parity and relative links
    buckets = sorted({str(info["bucket"]) for info in skills.values()})
    for bucket in buckets:
        bucket_readme = skills_root / bucket / "README.md"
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
        errors.extend(check_relative_links(bucket_readme, repo_root))

    # 5. Check relative links inside all Markdown files of every published skill
    for _, info in sorted(skills.items()):
        skill_dir = Path(str(info["skill_md"])).parent
        for md_path in sorted(skill_dir.rglob("*.md")):
            errors.extend(check_relative_links(md_path, repo_root))

    return errors, skills


def print_stats(skills: dict[str, dict[str, object]]) -> None:
    model_skills = [
        (int(info["description_chars"]), name)
        for name, info in skills.items()
        if info["invocation"] == "model"
    ]
    print("\nAlways-on (model-invoked) description chars:")
    for chars, name in sorted(model_skills, reverse=True):
        print(f"  {chars:4d}  {name}")
    print(f"  ----  total: {sum(c for c, _ in model_skills)}")

    largest = sorted(
        ((int(info["bytes"]), name, str(info["local_path"])) for name, info in skills.items()),
        reverse=True,
    )[:5]
    print("\nLargest SKILL.md files:")
    for size, name, path in largest:
        print(f"  {size:6d} bytes  {path}/SKILL.md")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate puquan-skills repository invariants.")
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Print always-on description character breakdown and largest SKILL.md files",
    )
    args = parser.parse_args(argv)

    errors, skills = check_repo(REPO_ROOT)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"check-skills: FAILED ({len(errors)} issue(s))", file=sys.stderr)
        return 1

    model_count = sum(1 for info in skills.values() if info["invocation"] == "model")
    user_count = sum(1 for info in skills.values() if info["invocation"] == "user")
    always_on_chars = sum(
        int(info["description_chars"]) for info in skills.values() if info["invocation"] == "model"
    )
    total = model_count + user_count
    print(
        f"check-skills: OK ({total} skills: {model_count} model-invoked "
        f"[{always_on_chars} always-on desc chars], {user_count} user-invoked)"
    )
    if args.stats:
        print_stats(skills)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
