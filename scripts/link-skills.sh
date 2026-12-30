#!/usr/bin/env bash
set -euo pipefail
shopt -s nullglob dotglob

# Symlinks every published skill in this repository into local agent skill directories:
#   - ~/.agents/skills (Pi, Codex, Cursor, OpenCode, etc.)
#   - ~/.claude/skills (Claude Code)
#   - ~/.gemini/config/skills (Google Antigravity)
#
# Usage:
#   ./scripts/link-skills.sh                 # validate, link all skills, prune stale repo links & .DS_Store
#   ./scripts/link-skills.sh --clean         # also remove broken symlinks pointing outside this repo
#   ./scripts/link-skills.sh --dest <dir>    # override destination directory (repeatable)
#   ./scripts/link-skills.sh --repo <dir>    # override repository root
#   ./scripts/link-skills.sh --skip-check    # skip running scripts/check-skills.py before linking
#   ./scripts/link-skills.sh -v | --verbose  # print every linked skill

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd -P)"
REPO_RAW="$(cd "$SCRIPT_DIR/.." && pwd)"
REPO="$(cd "$SCRIPT_DIR/.." && pwd -P)"
DESTS=()
CLEAN_BROKEN=false
SKIP_CHECK=false
VERBOSE=false

usage() {
  cat <<'EOF'
Usage: link-skills.sh [options]

Options:
  --clean          Also remove broken symlinks pointing outside this repo
  --dest <dir>     Target skills directory (repeatable; defaults to ~/.agents/skills, ~/.claude/skills, and ~/.gemini/config/skills)
  --repo <dir>     Repository root (defaults to parent of scripts/)
  --skip-check     Skip running scripts/check-skills.py before linking
  -v, --verbose    Print every linked skill
  -h, --help       Show this help
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --clean)
      CLEAN_BROKEN=true
      shift
      ;;
    --dest)
      [[ $# -ge 2 ]] || { echo "error: --dest requires a directory path" >&2; exit 2; }
      DESTS+=("$2")
      shift 2
      ;;
    --repo)
      [[ $# -ge 2 ]] || { echo "error: --repo requires a directory path" >&2; exit 2; }
      REPO_RAW="${2%/}"
      REPO="$(cd "$2" && pwd -P)"
      shift 2
      ;;
    --skip-check)
      SKIP_CHECK=true
      shift
      ;;
    -v|--verbose)
      VERBOSE=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "error: unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ ${#DESTS[@]} -eq 0 ]]; then
  DESTS=("$HOME/.agents/skills" "$HOME/.claude/skills" "$HOME/.gemini/config/skills")
fi

if [[ "$SKIP_CHECK" == false && -f "$REPO/scripts/check-skills.py" ]]; then
  python3 "$REPO/scripts/check-skills.py"
fi

if [[ ! -d "$REPO/skills" ]]; then
  echo "error: skills directory not found under $REPO" >&2
  exit 1
fi

names=()
srcs=()

has_name() {
  local needle="$1"
  local existing
  for existing in "${names[@]+"${names[@]}"}"; do
    if [[ "$existing" == "$needle" ]]; then
      return 0
    fi
  done
  return 1
}

is_repo_target() {
  local raw="$1"
  if [[ "$raw" == "$REPO/"* || "$raw" == "$REPO_RAW/"* ]]; then
    return 0
  fi
  if [[ -e "$raw" ]]; then
    local resolved
    resolved="$(cd "$(dirname "$raw")" 2>/dev/null && pwd -P)/$(basename "$raw")"
    [[ "$resolved" == "$REPO/"* ]] && return 0
  fi
  return 1
}

while IFS= read -r -d '' skill_md; do
  src="$(dirname "$skill_md")"
  name="$(basename "$src")"
  if has_name "$name"; then
    echo "error: duplicate skill name '$name' at $src" >&2
    exit 1
  fi
  names+=("$name")
  srcs+=("$src")
done < <(find "$REPO/skills" -mindepth 3 -maxdepth 3 -name SKILL.md -print0 | sort -z)

if [[ ${#names[@]} -eq 0 ]]; then
  echo "error: no published skills found under $REPO/skills" >&2
  exit 1
fi

for DEST in "${DESTS[@]}"; do
  if [[ -L "$DEST" ]]; then
    echo "error: $DEST is itself a symlink; expected a directory." >&2
    exit 1
  fi

  mkdir -p "$DEST"

  pruned=0
  for entry in "$DEST"/*; do
    base="$(basename "$entry")"
    [[ "$base" == "." || "$base" == ".." ]] && continue

    if [[ "$base" == ".DS_Store" ]]; then
      rm -f "$entry"
      pruned=$((pruned + 1))
      echo "pruned OS artifact: $entry"
      continue
    fi

    [[ -L "$entry" ]] || continue
    target_raw="$(readlink "$entry")"

    if [[ ! -e "$entry" ]]; then
      if [[ "$CLEAN_BROKEN" == true ]] || is_repo_target "$target_raw"; then
        rm -f "$entry"
        pruned=$((pruned + 1))
        echo "pruned broken symlink: $entry -> $target_raw"
      fi
    elif is_repo_target "$target_raw" && ! has_name "$base"; then
      rm -f "$entry"
      pruned=$((pruned + 1))
      echo "pruned stale repo symlink: $entry -> $target_raw"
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
    if [[ "$VERBOSE" == true ]]; then
      echo "linked $name -> $src ($DEST)"
    fi
  done

  # Post-link verification
  linked_count=0
  broken_count=0
  externals=()
  for entry in "$DEST"/*; do
    base="$(basename "$entry")"
    [[ "$base" == "." || "$base" == ".." ]] && continue

    if [[ -L "$entry" ]]; then
      target_raw="$(readlink "$entry")"
      if [[ ! -e "$entry" ]]; then
        broken_count=$((broken_count + 1))
      elif [[ "$target_raw" == "$REPO/skills/"* ]]; then
        linked_count=$((linked_count + 1))
      else
        externals+=("$base")
      fi
    else
      externals+=("$base")
    fi
  done

  if [[ "$linked_count" -ne "${#names[@]}" ]]; then
    echo "error: $DEST linked $linked_count/${#names[@]} skills" >&2
    exit 1
  fi

  if [[ ${#externals[@]} -eq 0 && "$broken_count" -eq 0 ]]; then
    echo "$DEST: $linked_count linked, $pruned pruned, 0 broken (clean)"
  else
    extra_msg=""
    if [[ ${#externals[@]} -gt 0 ]]; then
      ext_list="$(IFS=", "; echo "${externals[*]}")"
      extra_msg=", ${#externals[@]} external ($ext_list)"
    fi
    echo "$DEST: $linked_count linked, $pruned pruned, $broken_count broken${extra_msg}"
  fi
done
