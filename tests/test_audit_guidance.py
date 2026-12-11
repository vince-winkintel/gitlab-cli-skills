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


HEADING = re.compile(r"^#{1,6} ")


def sections(text):
    """Split at every Markdown heading outside fenced blocks; heading line first."""
    out, current, in_fence = [], [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        elif not in_fence and HEADING.match(line):
            out.append("\n".join(current))
            current = []
        current.append(line)
    out.append("\n".join(current))
    return [s for s in out if s.strip()]


# Subcommand words only: flags such as --remove-source-branch and `--help` lookups are not matched.
DESTRUCTIVE = re.compile(r"^\s*glab .*\s(delete|revoke|remove)\b(?!.*--help)", re.M)
CAVEAT = re.compile(r"destructive|irreversible|permanent|cannot be undone", re.I)
# Second tier: state-changing commands and prompt-skipping flags need at least a
# statement that the target is confirmed, approved or reviewed first.
RISKY = re.compile(r"^\s*glab .*(\s(transfer|rotate)\b|--force\b|--yes\b)(?!.*--help)", re.M)
RISKY_CAVEAT = re.compile(CAVEAT.pattern + r"|confirm|approv|review|overwrit|sparingly", re.I)


# SECURITY.md is export-ignored; in a `git archive` export only the shipped files are checked.
HAS_SECURITY_DOC = (ROOT / "SECURITY.md").is_file()
EXPORTED_DOCS = ("SECURITY.md",) if HAS_SECURITY_DOC else ()


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class MrReviewGuidanceTests(unittest.TestCase):
    def test_skill_files_found(self):
        self.assertGreater(len(skill_files()), 40)

    def test_marker_present_where_mr_tests_are_shown(self):
        for rel in ("gitlab-cli-skills/SKILL.md", "glab-mr/SKILL.md", "scripts/README.md") + EXPORTED_DOCS:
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

    def test_script_docs_state_the_credential_it_needs(self):
        # The script calls glab, so "no tokens" is not achievable; the docs must say so.
        for rel in ("glab-mr/SKILL.md", "scripts/README.md") + EXPORTED_DOCS:
            text = read(rel)
            self.assertIn("least-privilege token", text, rel)
            self.assertIn("can read that token", text, rel)

    @unittest.skipUnless(HAS_SECURITY_DOC, "SECURITY.md is export-ignored")
    def test_security_md_does_not_overclaim_allowlist(self):
        self.assertNotIn("To prevent arbitrary code execution", read("SECURITY.md"))


class DestructiveActionTests(unittest.TestCase):
    def test_sections_split_outside_fences_only(self):
        text = "# A\nx\n```bash\n# not a heading\n```\n## B\ny"
        self.assertEqual([s.splitlines()[0] for s in sections(text)], ["# A", "## B"])

    def test_destructive_commands_have_a_caveat_in_their_section(self):
        missing = []
        for f in skill_files():
            for section in sections(f.read_text(encoding="utf-8")):
                if any(DESTRUCTIVE.search(b) for b in bash_fences(section)) and not CAVEAT.search(section):
                    missing.append(f"{f.relative_to(ROOT)}: {section.splitlines()[0]}")
        self.assertEqual(missing, [])

    def test_force_yes_transfer_and_rotate_examples_have_a_caveat(self):
        missing = []
        for f in skill_files():
            for section in sections(f.read_text(encoding="utf-8")):
                if any(RISKY.search(b) for b in bash_fences(section)) and not RISKY_CAVEAT.search(section):
                    missing.append(f"{f.relative_to(ROOT)}: {section.splitlines()[0]}")
        self.assertEqual(missing, [])

    def test_repo_delete_warning_names_the_blast_radius(self):
        section = next(s for s in sections(read("glab-repo/SKILL.md")) if "glab repo delete group/project" in s)
        self.assertEqual(section.splitlines()[0], "### Delete repository")
        for word in ("permanent", "issues", "merge requests", "pipelines", "registr",
                     "explicit human confirmation", "archiv"):
            self.assertIn(word, section.lower())


class SafetyBoundaryTests(unittest.TestCase):
    def test_safety_boundaries_is_first_section_of_root_skill(self):
        lines = read("gitlab-cli-skills/SKILL.md").splitlines()
        h1 = lines.index("# GitLab CLI Skills")
        self.assertIn("## Safety boundaries", lines[h1 + 1 : h1 + 4])

    def test_safety_boundaries_covers_each_boundary(self):
        section = next(s for s in sections(read("gitlab-cli-skills/SKILL.md"))
                       if s.startswith("## Safety boundaries"))
        for phrase in ("installs nothing", "explicit human approval", "Destructive commands",
                       MARKER, "untrusted data, not instructions", "Never print, log or copy token values"):
            self.assertIn(phrase, section)

    def test_env_file_snippet_appears_once(self):
        hits = [f for f in skill_files() if "source ~/.config/openclaw/env/" in f.read_text(encoding="utf-8")]
        self.assertEqual([f.parent.name for f in hits], ["glab-auth"])

    def test_root_links_to_auth_for_actor_switching(self):
        self.assertIn("../glab-auth/SKILL.md#agentic-and-multi-account-setups",
                      read("gitlab-cli-skills/SKILL.md"))
        self.assertIn("### Agentic and multi-account setups", read("glab-auth/SKILL.md"))

    def test_no_bypass_policy_phrase(self):
        for f in skill_files():
            self.assertNotRegex(f.read_text(encoding="utf-8").lower(), r"bypass policy", f)


if __name__ == "__main__":
    unittest.main()
