"""Test the ClawHub bundle checker and builder against temp directories only.

Nothing is published and no network or glab command runs. Set SKILL_TEST_ROOT
to test an isolated export with this same test file.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(os.environ.get("SKILL_TEST_ROOT", Path(__file__).resolve().parents[1]))
CHECKER = ROOT / "scripts/check-skill-bundle.py"
BUILDER = "scripts/build-clawhub-skill.sh"


def check(files, *args):
    """Write files into a temp dir, run the checker on it, return (rc, stdout)."""
    with tempfile.TemporaryDirectory() as tmp:
        for rel, body in files.items():
            path = Path(tmp, rel)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(CHECKER), tmp, *args],
            capture_output=True, text=True, timeout=60,
        )
        return result.returncode, result.stdout


class CheckerTests(unittest.TestCase):
    def test_clean_bundle_passes(self):
        rc, out = check({"SKILL.md": "[a](glab-x/SKILL.md)", "glab-x/SKILL.md": "[up](../SKILL.md#top)"})
        self.assertEqual(rc, 0, out)
        self.assertIn("OK 2 files, 2 links", out)

    def test_missing_target_reported(self):
        rc, out = check({"SKILL.md": "[a](references/missing.md)"})
        self.assertEqual(rc, 1)
        self.assertIn("BROKEN_LINK SKILL.md: references/missing.md", out)

    def test_urls_anchors_and_fenced_examples_ignored(self):
        body = "[u](https://x.test/a) [m](mailto:a@x.test) [h](#here)\n```md\n[ex](nope.md)\n```\n"
        rc, out = check({"SKILL.md": body})
        self.assertEqual(rc, 0, out)
        self.assertIn("OK 1 files, 0 links", out)

    def test_indented_fence_and_inline_code_ignored(self):
        body = "1. step\n   ```bash\n   echo '[x](gone.md)'\n   ```\nUse `[label](path.md)` syntax.\n"
        rc, out = check({"SKILL.md": body})
        self.assertEqual(rc, 0, out)

    def test_link_with_title_and_query_resolves(self):
        rc, out = check({"SKILL.md": '[a](ref.md "Title") [b](ref.md?x=1#frag)', "ref.md": "x"})
        self.assertEqual(rc, 0, out)
        self.assertIn("OK 2 files, 2 links", out)

    def test_link_to_directory_resolves(self):
        rc, out = check({"SKILL.md": "[d](glab-x) [e](glab-x/)", "glab-x/SKILL.md": "x"})
        self.assertEqual(rc, 0, out)

    def test_link_escaping_bundle_is_broken(self):
        rc, out = check({"SKILL.md": "[s](../SECURITY.md)"})
        self.assertEqual(rc, 1)
        self.assertIn("BROKEN_LINK SKILL.md: ../SECURITY.md", out)

    def test_broken_link_in_nested_file_uses_relative_path(self):
        rc, out = check({"SKILL.md": "x", "glab-x/references/a.md": "[b](../../nope.md)"})
        self.assertEqual(rc, 1)
        self.assertIn("BROKEN_LINK glab-x/references/a.md: ../../nope.md", out)

    def test_size_budgets(self):
        rc, out = check({"SKILL.md": "x" * 11, "ref.md": "y" * 30},
                        "--max-skill-bytes", "10", "--max-file-bytes", "20")
        self.assertEqual(rc, 1)
        self.assertIn("TOO_LARGE SKILL.md: 11 > 10", out)
        self.assertIn("TOO_LARGE ref.md: 30 > 20", out)

    def test_missing_directory_is_an_error(self):
        result = subprocess.run([sys.executable, str(CHECKER), "/nonexistent/bundle"],
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
