#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: bash scripts/install.sh [--target <path>]

Without --target, link every skill into both:
  ~/.claude/skills/
  ~/.config/opencode/skills/

With --target, link skills into that directory only.
Existing destinations are left untouched.
USAGE
}

custom_target=""
while (($#)); do
  case "$1" in
    --target)
      if (($# < 2)) || [[ -z "$2" ]]; then
        echo "Error: --target requires a directory path." >&2
        usage >&2
        exit 2
      fi
      custom_target=$2
      shift 2
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      echo "Error: unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo_root=$(cd -- "$script_dir/.." && pwd)
skills_dir="$repo_root/skills"

if [[ ! -d "$skills_dir" ]]; then
  echo "Error: skills directory not found: $skills_dir" >&2
  exit 1
fi

if [[ -n "$custom_target" ]]; then
  targets=("$custom_target")
else
  targets=("$HOME/.claude/skills" "$HOME/.config/opencode/skills")
fi

found=0
for skill_dir in "$skills_dir"/*; do
  [[ -d "$skill_dir" && -f "$skill_dir/SKILL.md" ]] || continue
  found=1
  skill_name=$(basename -- "$skill_dir")

  for target in "${targets[@]}"; do
    mkdir -p -- "$target"
    destination="$target/$skill_name"

    if [[ -e "$destination" || -L "$destination" ]]; then
      printf 'Skip (already exists): %s\n' "$destination"
      continue
    fi

    ln -s "$skill_dir" "$destination"
    printf 'Linked %s -> %s\n' "$destination" "$skill_dir"
  done
done

if ((found == 0)); then
  echo "No skill folders containing SKILL.md were found in $skills_dir" >&2
  exit 1
fi
