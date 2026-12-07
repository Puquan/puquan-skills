#!/usr/bin/env python3
"""Check upstream repositories for changes and newly added skills since last sync.

Commands:
  python3 scripts/check-upstreams.py [--skill NAME]
      Compare each upstream's remote HEAD against upstreams.json, report whether
      watched paths changed since last_synced_sha, and flag any new upstream
      skills added under skills_roots since last_scanned_sha.

  python3 scripts/check-upstreams.py --diff NAME
      Print the exact upstream `git log` and `git diff` for watched paths of
      skill NAME since its last_synced_sha (plus any prior skipped notes).

  python3 scripts/check-upstreams.py --bump [NAME | --all]
      Advance last_synced_sha for watched skills (and last_scanned_sha when
      --all is used) to remote HEAD after porting changes.

  python3 scripts/check-upstreams.py --skip NAME --reason "WHY"
      Advance last_synced_sha for NAME to remote HEAD while appending a
      structured entry to `skipped` in upstreams.json so the decision is
      traceable later.

  python3 scripts/check-upstreams.py --bump-discovery [UPSTREAM | --all]
      Advance last_scanned_sha for upstream skill discovery without touching
      individual skill sync watermarks.
"""

from __future__ import annotations

import argparse
from datetime import date
import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MANIFEST_PATH = os.path.join(REPO_ROOT, "upstreams.json")


def load_manifest() -> dict:
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        return json.load(f)


def save_manifest(data: dict) -> None:
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def remote_head(repo_url: str, branch: str = "HEAD") -> str:
    ref = f"refs/heads/{branch}" if branch != "HEAD" else "HEAD"
    out = subprocess.check_output(["git", "ls-remote", repo_url, ref], text=True).strip()
    if not out:
        out = subprocess.check_output(["git", "ls-remote", repo_url, "HEAD"], text=True).strip()
    return out.split()[0]


class RepoCache:
    """Fetches a blobless temp git repo at most once per upstream per run."""

    def __init__(self) -> None:
        self._dirs: dict[str, str] = {}

    def get(self, repo_url: str, shas: list[str]) -> str:
        tmp = self._dirs.get(repo_url)
        if tmp is None:
            tmp = tempfile.mkdtemp(prefix="puquan-upstream-")
            subprocess.run(["git", "init", "-q", tmp], check=True)
            subprocess.run(["git", "-C", tmp, "remote", "add", "origin", repo_url], check=True)
            self._dirs[repo_url] = tmp
        for sha in shas:
            if not sha:
                continue
            has_obj = subprocess.run(
                ["git", "-C", tmp, "cat-file", "-e", f"{sha}^{{commit}}"],
                capture_output=True,
            ).returncode == 0
            if not has_obj:
                subprocess.run(
                    ["git", "-C", tmp, "fetch", "-q", "--filter=blob:none", "origin", sha],
                    check=False,
                )
        return tmp

    def close(self) -> None:
        for tmp in self._dirs.values():
            shutil.rmtree(tmp, ignore_errors=True)
        self._dirs.clear()


def inspect_path_changes(cache: RepoCache, repo_url: str, base_sha: str, head_sha: str, paths: list[str], full_diff: bool) -> tuple[str, str]:
    tmp = cache.get(repo_url, [head_sha, base_sha])
    rng = f"{base_sha}..{head_sha}"
    log_out = subprocess.check_output(
        ["git", "-C", tmp, "log", "--oneline", rng, "--", *paths],
        text=True,
    ).strip()
    if not full_diff or not log_out:
        return log_out, ""
    diff_out = subprocess.check_output(
        ["git", "-C", tmp, "diff", rng, "--", *paths],
        text=True,
    ).strip()
    return log_out, diff_out


def find_new_upstream_skills(cache: RepoCache, repo_url: str, base_sha: str, head_sha: str, roots: list[str]) -> list[str]:
    """Return newly added SKILL.md paths under skills_roots between base_sha and head_sha."""
    if not roots or not base_sha or base_sha == head_sha:
        return []
    tmp = cache.get(repo_url, [head_sha, base_sha])
    out = subprocess.check_output(
        ["git", "-C", tmp, "diff", "--name-only", "--diff-filter=A", f"{base_sha}..{head_sha}", "--", *roots],
        text=True,
    ).strip()
    if not out:
        return []
    return sorted(p for p in out.splitlines() if p.endswith("/SKILL.md") or p == "SKILL.md")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Track upstream skill repositories.")
    parser.add_argument("--skill", help="Filter status check to one local skill name")
    parser.add_argument("--diff", metavar="SKILL", help="Show upstream git log + diff for SKILL")
    parser.add_argument(
        "--bump",
        nargs="?",
        const="--all",
        metavar="SKILL",
        help="Bump last_synced_sha to remote HEAD (pass skill name, omit, or combine with --all)",
    )
    parser.add_argument("--skip", metavar="SKILL", help="Bump last_synced_sha for SKILL and record skip reason in upstreams.json")
    parser.add_argument("--reason", help="Reason for --skip (required with --skip)")
    parser.add_argument(
        "--bump-discovery",
        nargs="?",
        const="--all",
        metavar="UPSTREAM",
        help="Advance last_scanned_sha for upstream new-skill discovery (pass upstream name, omit, or combine with --all)",
    )
    parser.add_argument(
        "--all",
        dest="all_targets",
        action="store_true",
        help="Target all skills with --bump or all upstreams with --bump-discovery",
    )
    args = parser.parse_args(argv)

    actions = sum(bool(x) for x in (args.diff, args.bump, args.skip, args.bump_discovery))
    if actions > 1:
        parser.error("choose at most one of --diff, --bump, --skip, or --bump-discovery")

    if args.all_targets:
        if args.bump is not None:
            if args.bump != "--all":
                parser.error("--all cannot be combined with an explicit skill name for --bump")
        elif args.bump_discovery is not None:
            if args.bump_discovery != "--all":
                parser.error("--all cannot be combined with an explicit upstream name for --bump-discovery")
        else:
            parser.error("--all requires --bump or --bump-discovery")

    if args.bump == "all":
        args.bump = "--all"
    if args.bump_discovery == "all":
        args.bump_discovery = "--all"

    if args.skip and not args.reason:
        parser.error('--skip requires --reason "..."')

    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    manifest = load_manifest()
    repos = manifest["upstreams"]
    skills = manifest["skills"]

    target_skill = args.diff or args.skill or args.skip
    if target_skill and target_skill not in skills:
        print(f"error: unknown skill '{target_skill}' in upstreams.json", file=sys.stderr)
        return 2

    # Collect required upstream HEADs once
    needed_upstreams: set[str] = set()
    if args.bump_discovery:
        if args.bump_discovery == "--all":
            needed_upstreams.update(repos.keys())
        elif args.bump_discovery in repos:
            needed_upstreams.add(args.bump_discovery)
        else:
            print(f"error: unknown upstream '{args.bump_discovery}'", file=sys.stderr)
            return 2
    else:
        for sname, sdata in skills.items():
            if target_skill and sname != target_skill:
                continue
            if args.bump and args.bump != "--all" and sname != args.bump:
                continue
            for src in sdata.get("sources", []):
                needed_upstreams.add(src["upstream"])
        if not target_skill and not args.bump:
            needed_upstreams.update(repos.keys())

    heads: dict[str, str] = {}
    for ukey in sorted(needed_upstreams):
        uinfo = repos[ukey]
        heads[ukey] = remote_head(uinfo["repo"], uinfo.get("branch", "main"))

    today = date.today().isoformat()

    if args.bump_discovery:
        bumped = 0
        for ukey in sorted(needed_upstreams):
            if repos[ukey].get("last_scanned_sha") != heads[ukey]:
                repos[ukey]["last_scanned_sha"] = heads[ukey]
                bumped += 1
        save_manifest(manifest)
        print(f"bumped discovery watermark for {bumped} upstream(s) ({today}).")
        return 0

    if args.skip:
        sdata = skills[args.skip]
        sources = sdata.get("sources", [])
        if not sources:
            print(f"error: '{args.skip}' has no upstream sources.", file=sys.stderr)
            return 2
        skipped_list = sdata.setdefault("skipped", [])
        recorded = 0
        for src in sources:
            ukey = src["upstream"]
            old_sha = src.get("last_synced_sha", "")
            new_sha = heads[ukey]
            if old_sha != new_sha:
                skipped_list.append(
                    {
                        "upstream": ukey,
                        "from_sha": old_sha,
                        "to_sha": new_sha,
                        "date": today,
                        "reason": args.reason,
                    }
                )
                src["last_synced_sha"] = new_sha
                src["last_synced_at"] = today
                recorded += 1
        save_manifest(manifest)
        print(f"skipped {args.skip}: recorded {recorded} skip entry(s) and advanced SHA ({today}).")
        return 0

    if args.bump:
        if args.bump != "--all" and args.bump not in skills:
            print(f"error: unknown skill '{args.bump}'", file=sys.stderr)
            return 2
        bumped = 0
        for sname, sdata in skills.items():
            if args.bump != "--all" and sname != args.bump:
                continue
            for src in sdata.get("sources", []):
                new_sha = heads[src["upstream"]]
                if src.get("last_synced_sha") != new_sha:
                    src["last_synced_sha"] = new_sha
                    src["last_synced_at"] = today
                    bumped += 1
        if args.bump == "--all":
            for ukey, uinfo in repos.items():
                if ukey in heads:
                    uinfo["last_scanned_sha"] = heads[ukey]
        save_manifest(manifest)
        print(f"bumped {bumped} upstream source entry(s) to current HEAD ({today}).")
        return 0

    cache = RepoCache()
    try:
        if args.diff:
            sdata = skills[args.diff]
            sources = sdata.get("sources", [])
            if not sources:
                print(f"{args.diff}: original local skill (no upstream sources).")
                return 0
            print(f"=== {args.diff} ({sdata['local_path']}) ===")
            print(f"Relationship : {sdata['relationship']}")
            print(f"Customizations to preserve: {sdata.get('local_customizations', 'none')}")
            prior_skips = sdata.get("skipped", [])
            if prior_skips:
                print("Prior skipped decisions:")
                for sk in prior_skips[-5:]:
                    print(f"  - [{sk['date']}] {sk['upstream']} {sk['from_sha'][:8]}..{sk['to_sha'][:8]}: {sk['reason']}")
            print()
            for src in sources:
                ukey = src["upstream"]
                repo_url = repos[ukey]["repo"]
                base_sha = src["last_synced_sha"]
                head_sha = heads[ukey]
                paths = src["paths"]
                print(f"--- Upstream: {ukey} ({repo_url}) | paths={paths} ---")
                if base_sha == head_sha:
                    print(f"up-to-date at {head_sha[:10]}\n")
                    continue
                log_out, diff_out = inspect_path_changes(cache, repo_url, base_sha, head_sha, paths, full_diff=True)
                if not log_out:
                    print(f"repo HEAD moved ({base_sha[:8]} -> {head_sha[:8]}), but watched paths have NO changes.\n")
                else:
                    print(f"Commits ({base_sha[:8]}..{head_sha[:8]}):\n{log_out}\n")
                    print(f"Diff:\n{diff_out}\n")
            return 0

        # Default status summary
        updates_found = 0
        stale_shas_no_path_change = 0
        for sname, sdata in sorted(skills.items()):
            if args.skill and sname != args.skill:
                continue
            sources = sdata.get("sources", [])
            if not sources:
                print(f"[local-only]  {sname:26} ({sdata['local_path']})")
                continue
            for src in sources:
                ukey = src["upstream"]
                base_sha = src["last_synced_sha"]
                head_sha = heads[ukey]
                paths = src["paths"]
                if base_sha == head_sha:
                    print(f"[up-to-date]  {sname:26} <- {ukey}@{head_sha[:8]}")
                else:
                    log_out, _ = inspect_path_changes(cache, repos[ukey]["repo"], base_sha, head_sha, paths, full_diff=False)
                    if log_out:
                        cnt = len(log_out.splitlines())
                        updates_found += 1
                        print(f"[CHANGED:{cnt:2d}]  {sname:26} <- {ukey} ({base_sha[:8]}..{head_sha[:8]}) paths={paths}")
                    else:
                        stale_shas_no_path_change += 1
                        print(f"[unchanged]   {sname:26} <- {ukey} (repo moved {base_sha[:8]}..{head_sha[:8]}, watched paths untouched)")

        # New upstream skill discovery (only when running full scan without --skill filter)
        new_skills_total = 0
        if not args.skill:
            discovered_lines: list[str] = []
            for ukey, uinfo in sorted(repos.items()):
                roots = uinfo.get("skills_roots", [])
                base_sha = uinfo.get("last_scanned_sha", "")
                head_sha = heads.get(ukey, "")
                added = find_new_upstream_skills(cache, uinfo["repo"], base_sha, head_sha, roots)
                for p in added:
                    new_skills_total += 1
                    discovered_lines.append(f"[NEW SKILL]   {ukey:18} -> {p}")
            if discovered_lines:
                print("\nNewly added upstream skills since last_scanned_sha:")
                for ln in discovered_lines:
                    print(ln)

        print(
            f"\nSummary: {updates_found} source(s) with path changes, "
            f"{stale_shas_no_path_change} repo-moved without path changes, "
            f"{new_skills_total} newly added upstream skill(s)."
        )
        return 0
    finally:
        cache.close()


if __name__ == "__main__":
    sys.exit(main())
