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
#             It is replaced on every successful run. Inside the repo it must
#             be under dist/. An existing non-empty directory is replaced only
#             if it is a previous gitlab-cli-skills bundle. A failed build
#             leaves the previous output untouched.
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
# directory are never bundled. The build stops if the root SKILL.md or
# SECURITY.md is itself a symlink.
#
# Build from a git clone: SECURITY.md is export-ignored, so a `git archive`
# export or release source archive does not contain it and the build stops.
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
SECURITY_DOC="$REPO_ROOT/SECURITY.md"
if [[ ! -f "$TOP_LEVEL" ]]; then
  echo "Error: $TOP_LEVEL not found; is --root a gitlab-cli-skills checkout?" >&2
  exit 1
fi
# These two files are read directly rather than through copy_tree, so its
# symlink exclusion does not cover them: a symlink here would copy whatever it
# points at, possibly a file outside the repo, into the published bundle.
for required in "$TOP_LEVEL" "$SECURITY_DOC" "$REPO_ROOT/gitlab-cli-skills"; do
  if [[ -L "$required" ]]; then
    echo "Error: $required is a symlink; refusing to bundle its target." >&2
    exit 1
  fi
done
if [[ ! -f "$SECURITY_DOC" ]]; then
  echo "Error: $SECURITY_DOC is missing. Sub-skills link to it, so the bundle needs it." >&2
  echo "SECURITY.md is export-ignored in .gitattributes: build from a git clone, not from a" >&2
  echo "'git archive' export or a release source archive." >&2
  exit 1
fi

# ── Prepare the output directory ──────────────────────────────────────────────
# The output directory is replaced wholesale, so be strict about what it may be.
while [[ "$OUTPUT_DIR" == */ && "$OUTPUT_DIR" != "/" ]]; do OUTPUT_DIR="${OUTPUT_DIR%/}"; done
if [[ -L "$OUTPUT_DIR" ]]; then
  echo "Error: --output ($OUTPUT_DIR) is a symlink; refusing to replace it." >&2
  exit 1
fi
# Normalise ., .. and symlinked parents so the checks below see the real path.
OUTPUT_DIR="$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$OUTPUT_DIR")"

case "$REPO_ROOT/" in
  "$OUTPUT_DIR"/*)
    echo "Error: --output ($OUTPUT_DIR) is the repo root or contains it; refusing to replace it." >&2
    exit 1 ;;
esac
if [[ "$OUTPUT_DIR" == "/" ]]; then
  echo "Error: --output must not be /." >&2
  exit 1
fi
case "$OUTPUT_DIR/" in
  "$REPO_ROOT"/dist/*) ;;
  "$REPO_ROOT"/*)
    echo "Error: --output ($OUTPUT_DIR) is inside the repo but not under dist/; refusing so source skill directories cannot be replaced." >&2
    exit 1 ;;
esac

if [[ -e "$OUTPUT_DIR" ]]; then
  if [[ ! -d "$OUTPUT_DIR" ]]; then
    echo "Error: --output ($OUTPUT_DIR) exists and is not a directory." >&2
    exit 1
  fi
  if [[ -n "$(ls -A "$OUTPUT_DIR")" ]]; then
    # Only a previous bundle of this skill may be replaced.
    if [[ ! -f "$OUTPUT_DIR/SKILL.md" ]] || ! head -n 5 "$OUTPUT_DIR/SKILL.md" | grep -qx 'name: gitlab-cli-skills'; then
      echo "Error: --output ($OUTPUT_DIR) is not empty and is not a previous gitlab-cli-skills bundle; refusing to replace it." >&2
      exit 1
    fi
  fi
fi

# Build beside the destination and swap in only after the checks pass, so a
# failed build never leaves something that looks publishable.
mkdir -p "$(dirname "$OUTPUT_DIR")"
FINAL_DIR="$OUTPUT_DIR"
OUTPUT_DIR="$FINAL_DIR.building.$$"
rm -rf "$OUTPUT_DIR"
trap 'rm -rf "$OUTPUT_DIR"' EXIT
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
  # Never treat the build or destination directory as a sub-skill.
  if [[ "$REPO_ROOT/$sub_dir" == "$OUTPUT_DIR" || "$REPO_ROOT/$sub_dir" == "$FINAL_DIR" ]]; then
    continue
  fi
  copy_tree "$REPO_ROOT/$sub_dir" "$OUTPUT_DIR/$sub_dir"
  COUNT=$((COUNT + 1))
done < <(find "$REPO_ROOT" -mindepth 2 -maxdepth 2 -name "SKILL.md" -type f | LC_ALL=C sort)

# 3. SECURITY.md: sub-skills link to ../SECURITY.md (checked above: present, not a symlink).
cp -p "$SECURITY_DOC" "$OUTPUT_DIR/SECURITY.md"

# ── Verify, then swap into place ──────────────────────────────────────────────
python3 "$SCRIPT_DIR/check-skill-bundle.py" "$OUTPUT_DIR"

FILES=$(find "$OUTPUT_DIR" -type f | wc -l | tr -d ' ')
BYTES=$(find "$OUTPUT_DIR" -type f -exec cat {} + | wc -c | tr -d ' ')
LARGEST=$(cd "$OUTPUT_DIR" && find . -type f -exec wc -c {} + | grep -v ' total$' | sort -rn | head -1 | sed -e 's/^ *//' -e 's# \./# #')

rm -rf "$FINAL_DIR"
mv "$OUTPUT_DIR" "$FINAL_DIR"
trap - EXIT

echo ""
echo "✅ Done."
echo "   Sub-skills: $COUNT + top-level"
echo "   Files:      $FILES"
echo "   Bytes:      $BYTES"
echo "   Largest:    $LARGEST"
echo "   Output:     $FINAL_DIR"
