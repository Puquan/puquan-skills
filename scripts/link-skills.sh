#!/usr/bin/env bash
set -euo pipefail

# Symlinks every skill in this repository into local agent skill directories:
#   - ~/.agents/skills (Antigravity, Codex, Cursor, OpenCode, etc.)
#   - ~/.claude/skills (Claude Code)
#
# Usage:
#   ./scripts/link-skills.sh          # link all skills and prune broken links into this repo
#   ./scripts/link-skills.sh --clean  # also remove broken symlinks pointing to removed ~/.agents/skills paths

REPO="$(cd "$(dirname "$0")/.." && pwd)"
DESTS=("$HOME/.agents/skills" "$HOME/.claude/skills")
CLEAN_BROKEN=false
if [[ "${1:-}" == "--clean" ]]; then
  CLEAN_BROKEN=true
fi

names=()
srcs=()
while IFS= read -r -d '' skill_md; do
  src="$(dirname "$skill_md")"
  names+=("$(basename "$src")")
  srcs+=("$src")
done < <(find "$REPO/skills" -mindepth 3 -maxdepth 3 -name SKILL.md -print0 | sort -z)

for DEST in "${DESTS[@]}"; do
  if [[ -L "$DEST" ]]; then
    echo "error: $DEST is itself a symlink; expected a directory." >&2
    exit 1
  fi

  mkdir -p "$DEST"

  # Prune dangling symlinks inside $DEST when --clean is set or when pointing into $REPO
  for entry in "$DEST"/*; do
    [[ -L "$entry" ]] || continue
    if [[ ! -e "$entry" ]]; then
      target_raw="$(readlink "$entry")"
      if [[ "$CLEAN_BROKEN" == true || "$target_raw" == "$REPO"* ]]; then
        rm -f "$entry"
        echo "pruned broken symlink: $entry -> $target_raw"
      fi
    fi
  done

  for i in "${!names[@]}"; do
    name="${names[$i]}"
    src="${srcs[$i]}"
    target="$DEST/$name"

    if [[ -e "$target" && ! -L "$target" ]]; then
      rm -rf "$target"
    fi

    ln -sfn "$src" "$target"
    echo "linked $name -> $src ($DEST)"
  done
done
