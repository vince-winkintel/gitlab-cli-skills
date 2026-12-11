"""Pin the safety guidance added for the ClawHub audit remediation (issue #112).

These tests read Markdown only; nothing is executed. Set SKILL_TEST_ROOT to
test an isolated export with this same test file.
"""

import os
import re
import unittest
from pathlib import Path


ROOT = Path(os.environ.get("SKILL_TEST_ROOT", Path(__file__).resolve().parents[1]))

MARKER = "runs code written by the merge request author"
TEST_COMMANDS = ("npm test", "pnpm test", "yarn test", "make test", "cargo test", "pytest")

FENCE = re.compile(r"^[ \t]*```(?:bash|sh|shell)[^\n]*\n(.*?)^[ \t]*```", re.M | re.S)


def skill_files():
    """Every */SKILL.md directly under ROOT (root skill and sub-skills)."""
    return sorted(ROOT.glob("*/SKILL.md"))


def bash_fences(text):
    """Bodies of fenced shell blocks, indented or not."""
    return FENCE.findall(text)


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class MrReviewGuidanceTests(unittest.TestCase):
    def test_skill_files_found(self):
        self.assertGreater(len(skill_files()), 40)

    def test_marker_present_where_mr_tests_are_shown(self):
        for rel in ("gitlab-cli-skills/SKILL.md", "glab-mr/SKILL.md", "scripts/README.md", "SECURITY.md"):
            self.assertIn(MARKER, read(rel), rel)

    def test_no_fence_runs_tests_then_approves(self):
        for f in skill_files():
            for block in bash_fences(f.read_text(encoding="utf-8")):
                if "glab mr approve" in block:
                    self.assertFalse(any(t in block for t in TEST_COMMANDS), f)

    def test_no_fence_checks_out_mr_and_runs_tests(self):
        for f in skill_files():
            for block in bash_fences(f.read_text(encoding="utf-8")):
                if "glab mr checkout" in block:
                    self.assertFalse(any(t in block for t in TEST_COMMANDS), f)

    def test_auto_approval_wording_removed(self):
        for rel in ("glab-mr/SKILL.md", "scripts/README.md"):
            text = read(rel)
            self.assertNotIn("approves if passed", text, rel)
            self.assertNotIn("approve if passed", text, rel)
            self.assertIn("--isolated", text, rel)
            self.assertIn("--approve", text, rel)

    def test_script_examples_always_pass_isolated(self):
        for rel in ("glab-mr/SKILL.md", "scripts/README.md"):
            for block in bash_fences(read(rel)):
                for line in block.splitlines():
                    if re.search(r"mr-review-workflow\.sh\s+\d", line):
                        self.assertIn("--isolated", line, f"{rel}: {line}")

    def test_security_md_does_not_overclaim_allowlist(self):
        self.assertNotIn("To prevent arbitrary code execution", read("SECURITY.md"))


if __name__ == "__main__":
    unittest.main()
