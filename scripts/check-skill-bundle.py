#!/usr/bin/env python3
"""Check a built skill bundle before it is published.

Usage:
  python3 scripts/check-skill-bundle.py <dir> [--max-skill-bytes N] [--max-file-bytes N]

Reports, one per line on stdout:
  BROKEN_LINK <file>: <target>     a relative Markdown link that does not
                                   resolve to a file or directory in <dir>
  TOO_LARGE <file>: <bytes> > <limit>
  EMPTY_ROOT_SKILL SKILL.md        the top-level SKILL.md is missing or empty

Exit status: 0 when clean (last line "OK <files> files, <links> links"),
1 when any problem is reported, 2 on usage errors.

Links are `](target)` in .md files. Links inside fenced code blocks and inline
code spans are examples and are ignored, as are URLs (any scheme) and
same-page `#anchor` links. `#anchor` and `?query` suffixes are stripped
before resolving. Targets must match file names with exact case. A target that
resolves outside <dir> is reported as broken: the published bundle cannot
contain it. Reference-style links and HTML anchors are not checked.

The size limits are regression guards, not documented scanner limits: the
single merged 525 KB SKILL.md could only be partially inspected by the
ClawHub scanners (issue #112).
"""

import argparse
import os
import re
import sys
from pathlib import Path

DEFAULT_MAX_SKILL_BYTES = 65536
DEFAULT_MAX_FILE_BYTES = 153600

LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
INLINE_CODE = re.compile(r"`[^`\n]*`")


FENCE_LINE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")


def link_targets(text):
    """Yield link targets found outside fenced blocks and inline code.

    A fence opens with a run of three or more backticks or tildes and closes
    only on a line holding nothing but a run of the same character at least as
    long, so a ``` line inside a ```` block is content, not a close.
    """
    fence = None  # (character, run length) of the open fence
    for line in text.splitlines():
        match = FENCE_LINE.match(line)
        if fence is None:
            # A backtick fence's info string cannot contain a backtick.
            if match and not (match.group(1)[0] == "`" and "`" in match.group(2)):
                fence = (match.group(1)[0], len(match.group(1)))
                continue
        else:
            if (match and match.group(1)[0] == fence[0] and len(match.group(1)) >= fence[1]
                    and not match.group(2).strip()):
                fence = None
            continue
        for match in LINK.finditer(INLINE_CODE.sub("", line)):
            yield match.group(1)


def exists_exact(root, resolved):
    """True if resolved exists under root with exactly matching case.

    Path.exists() is case-insensitive on default macOS and Windows volumes, but
    a published bundle may be read on a case-sensitive one.
    """
    current = root
    for part in resolved.relative_to(root).parts:
        try:
            if part not in os.listdir(current):
                return False
        except OSError:
            return False
        current = current / part
    return True


def check(root, max_skill_bytes, max_file_bytes):
    """Return (problems, file_count, link_count) for the bundle at root."""
    problems = []
    link_count = 0
    files = sorted(p for p in root.rglob("*") if p.is_file())
    root_skill = root / "SKILL.md"
    if not root_skill.is_file() or not root_skill.read_text(encoding="utf-8", errors="replace").strip():
        problems.append("EMPTY_ROOT_SKILL SKILL.md")
    for path in files:
        rel = path.relative_to(root).as_posix()
        size = path.stat().st_size
        limit = max_skill_bytes if path.name == "SKILL.md" else max_file_bytes
        if size > limit:
            problems.append(f"TOO_LARGE {rel}: {size} > {limit}")
        if path.suffix != ".md":
            continue
        for target in link_targets(path.read_text(encoding="utf-8", errors="replace")):
            if target.startswith("#") or SCHEME.match(target):
                continue
            link_count += 1
            bare = re.split(r"[#?]", target, maxsplit=1)[0]
            resolved = (path.parent / bare).resolve()
            inside = resolved == root or root in resolved.parents
            if not bare or not inside or not exists_exact(root, resolved):
                problems.append(f"BROKEN_LINK {rel}: {target}")
    return problems, len(files), link_count


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a skill bundle for broken links and oversized files.")
    parser.add_argument("directory")
    parser.add_argument("--max-skill-bytes", type=int, default=DEFAULT_MAX_SKILL_BYTES)
    parser.add_argument("--max-file-bytes", type=int, default=DEFAULT_MAX_FILE_BYTES)
    args = parser.parse_args(argv)

    root = Path(args.directory).resolve()
    if not root.is_dir():
        print(f"error: not a directory: {args.directory}", file=sys.stderr)
        return 2

    problems, file_count, link_count = check(root, args.max_skill_bytes, args.max_file_bytes)
    for line in problems:
        print(line)
    if problems:
        return 1
    print(f"OK {file_count} files, {link_count} links")
    return 0


if __name__ == "__main__":
    sys.exit(main())
