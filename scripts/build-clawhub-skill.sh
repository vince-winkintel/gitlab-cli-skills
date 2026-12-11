#!/usr/bin/env bash
# build-clawhub-skill.sh
#
# Builds the multi-file skill bundle for ClawHub: a routing SKILL.md, every
# glab-* sub-skill in its own directory, and the reference and script files
# they link to.
#
# Why not claude-skill.zip: that build merges everything into one ~525 KB
# SKILL.md (Claude.ai requires a single file). ClawHub's security scanners
# could only partially inspect a file that size and could not resolve its
# links to sub-skill and reference files (issue #112).
#
# Usage:
#   bash scripts/build-clawhub-skill.sh [--output <dir>] [--root <repo-root>]
#
# Options:
#   --output  Bundle directory (default: <repo-root>/dist/clawhub/gitlab-cli-skills).
#             It is deleted and recreated on every run. An existing non-empty
#             directory is replaced only if it already looks like a bundle
#             (has a SKILL.md at its top level).
#   --root    Repo root directory (default: this script's parent directory)
#
# Bundle layout (mirrors the repo, so sub-skill links resolve unchanged):
#   SKILL.md                 gitlab-cli-skills/SKILL.md, frontmatter kept,
#                            ](../glab-*) links rewritten to ](glab-*)
#   references/ scripts/     gitlab-cli-skills/references/, gitlab-cli-skills/scripts/
#   glab-<name>/...          each top-level directory containing a SKILL.md
#   SECURITY.md              repo SECURITY.md (sub-skills link to ../SECURITY.md)
#
# Only .md, .sh, .py and .yml files are copied. Dotfiles, symlinks and every
# other file type are skipped, so local config or secrets left in a skill
# directory are never bundled.
#
# The last step runs check-skill-bundle.py; the build fails on unresolved
# relative links or files over the size budget. Nothing is published.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OUTPUT_DIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --output)
      [[ $# -ge 2 ]] || { echo "Missing value for --output" >&2; exit 1; }
      OUTPUT_DIR="$2"; shift 2 ;;
    --root)
      [[ $# -ge 2 ]] || { echo "Missing value for --root" >&2; exit 1; }
      REPO_ROOT="$2"; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

REPO_ROOT="$(cd "$REPO_ROOT" && pwd -P)"
if [[ -z "$OUTPUT_DIR" ]]; then
  OUTPUT_DIR="$REPO_ROOT/dist/clawhub/gitlab-cli-skills"
else
  case "$OUTPUT_DIR" in
    /*) ;;
    *) OUTPUT_DIR="$PWD/$OUTPUT_DIR" ;;
  esac
fi

TOP_LEVEL="$REPO_ROOT/gitlab-cli-skills/SKILL.md"
if [[ ! -f "$TOP_LEVEL" ]]; then
  echo "Error: $TOP_LEVEL not found; is --root a gitlab-cli-skills checkout?" >&2
  exit 1
fi

# ── Prepare the output directory ──────────────────────────────────────────────
# Resolve the output path (its parent must exist for pwd -P to work).
mkdir -p "$(dirname "$OUTPUT_DIR")"
OUTPUT_DIR="$(cd "$(dirname "$OUTPUT_DIR")" && pwd -P)/$(basename "$OUTPUT_DIR")"

case "$REPO_ROOT/" in
  "$OUTPUT_DIR"/*)
    echo "Error: --output ($OUTPUT_DIR) is the repo root or contains it; refusing to delete it." >&2
    exit 1 ;;
esac

if [[ -e "$OUTPUT_DIR" ]]; then
  if [[ ! -d "$OUTPUT_DIR" || -L "$OUTPUT_DIR" ]]; then
    echo "Error: --output ($OUTPUT_DIR) exists and is not a plain directory." >&2
    exit 1
  fi
  if [[ -n "$(ls -A "$OUTPUT_DIR")" && ! -f "$OUTPUT_DIR/SKILL.md" ]]; then
    echo "Error: --output ($OUTPUT_DIR) is not empty and is not a previous bundle (no SKILL.md); refusing to delete it." >&2
    exit 1
  fi
  rm -rf "$OUTPUT_DIR"
fi
mkdir -p "$OUTPUT_DIR"

# ── Helper: copy allowed files from one directory tree ────────────────────────
# copy_tree <source-dir> <dest-dir>
copy_tree() {
  local src="$1" dest="$2" file rel
  [[ -d "$src" ]] || return 0
  while IFS= read -r file; do
    rel="${file#"$src"/}"
    case "/$rel" in
      */.*) continue ;;                      # dotfiles and anything under a dot-directory
    esac
    case "$rel" in
      *.md|*.sh|*.py|*.yml) ;;
      *) continue ;;
    esac
    mkdir -p "$dest/$(dirname "$rel")"
    cp -p "$file" "$dest/$rel"
  done < <(find "$src" -type f | LC_ALL=C sort)
}

echo "Building ClawHub bundle from $REPO_ROOT..."

# 1. Root skill: frontmatter kept; sibling links become child links.
sed 's#](\.\./glab-#](glab-#g' "$TOP_LEVEL" > "$OUTPUT_DIR/SKILL.md"
copy_tree "$REPO_ROOT/gitlab-cli-skills/references" "$OUTPUT_DIR/references"
copy_tree "$REPO_ROOT/gitlab-cli-skills/scripts" "$OUTPUT_DIR/scripts"

# 2. Sub-skills: any top-level directory containing a SKILL.md.
COUNT=0
while IFS= read -r skill_file; do
  sub_dir="$(basename "$(dirname "$skill_file")")"
  case "$sub_dir" in
    gitlab-cli-skills|scripts|.*) continue ;;
  esac
  copy_tree "$REPO_ROOT/$sub_dir" "$OUTPUT_DIR/$sub_dir"
  COUNT=$((COUNT + 1))
done < <(find "$REPO_ROOT" -mindepth 2 -maxdepth 2 -name "SKILL.md" -type f | LC_ALL=C sort)

# 3. SECURITY.md: sub-skills link to ../SECURITY.md.
if [[ -f "$REPO_ROOT/SECURITY.md" ]]; then
  cp -p "$REPO_ROOT/SECURITY.md" "$OUTPUT_DIR/SECURITY.md"
fi

# ── Verify ────────────────────────────────────────────────────────────────────
python3 "$SCRIPT_DIR/check-skill-bundle.py" "$OUTPUT_DIR"

FILES=$(find "$OUTPUT_DIR" -type f | wc -l | tr -d ' ')
BYTES=$(find "$OUTPUT_DIR" -type f -exec cat {} + | wc -c | tr -d ' ')
LARGEST=$(find "$OUTPUT_DIR" -type f -exec wc -c {} + | grep -v ' total$' | sort -rn | head -1 | sed -e 's/^ *//' -e "s#$OUTPUT_DIR/##")
echo ""
echo "✅ Done."
echo "   Sub-skills: $COUNT + top-level"
echo "   Files:      $FILES"
echo "   Bytes:      $BYTES"
echo "   Largest:    $LARGEST"
echo "   Output:     $OUTPUT_DIR"
