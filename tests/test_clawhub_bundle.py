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


def build(root=ROOT):
    """Run the builder for root into a fresh temp dir; return (rc, output, bundle_dir)."""
    out_dir = Path(tempfile.mkdtemp()) / "bundle"
    result = subprocess.run(
        ["bash", str(Path(root) / BUILDER), "--root", str(root), "--output", str(out_dir)],
        capture_output=True, text=True, timeout=120,
    )
    return result.returncode, result.stdout + result.stderr, out_dir


def fixture_repo():
    """A minimal repo: root skill, one sub-skill, SECURITY.md and the build scripts."""
    repo = Path(tempfile.mkdtemp()) / "repo"
    (repo / "gitlab-cli-skills").mkdir(parents=True)
    (repo / "glab-x").mkdir()
    (repo / "scripts").mkdir()
    (repo / "gitlab-cli-skills/SKILL.md").write_text(
        "---\nname: gitlab-cli-skills\n---\n\n# Root\n\n[x](../glab-x/SKILL.md)\n", encoding="utf-8")
    (repo / "glab-x/SKILL.md").write_text("# x\n\n[s](../SECURITY.md)\n", encoding="utf-8")
    (repo / "SECURITY.md").write_text("# Security\n", encoding="utf-8")
    for name in ("build-clawhub-skill.sh", "check-skill-bundle.py"):
        shutil.copy(ROOT / "scripts" / name, repo / "scripts" / name)
    return repo


def bundled(directory):
    return {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}


class BuilderTests(unittest.TestCase):
    def test_real_repo_builds_clean(self):
        rc, out, d = build()
        self.assertEqual(rc, 0, out)
        root_skill = (d / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(root_skill.startswith("---\nname: gitlab-cli-skills\n"))
        self.assertIn("metadata:", root_skill.split("---")[1])
        self.assertNotIn("](../glab-", root_skill)
        self.assertIn("](glab-mr/SKILL.md)", root_skill)
        self.assertTrue((d / "glab-mr/SKILL.md").is_file())
        self.assertTrue((d / "glab-mr/scripts/mr-review-workflow.sh").is_file())
        self.assertTrue((d / "SECURITY.md").is_file())
        self.assertEqual((d / "glab-mr/SKILL.md").read_bytes(), (ROOT / "glab-mr/SKILL.md").read_bytes())

    def test_every_sub_skill_is_included(self):
        _, _, d = build()
        expected = {p.parent.name for p in ROOT.glob("glab-*/SKILL.md")}
        self.assertGreater(len(expected), 40)
        self.assertEqual({p.parent.name for p in d.glob("glab-*/SKILL.md")}, expected)

    def test_no_single_file_approaches_the_merged_size(self):
        _, _, d = build()
        self.assertLess(max(p.stat().st_size for p in d.rglob("*") if p.is_file()), 153601)

    def test_repo_only_files_are_not_bundled(self):
        _, _, d = build()
        names = bundled(d)
        for unwanted in ("VERSION", "README.md", "LICENSE", "security-audit-99.md", "security-audit-112.md"):
            self.assertNotIn(unwanted, names)
        self.assertFalse(any(n.startswith(("tests/", "docs/", ".")) for n in names), sorted(names)[:5])

    def test_scripts_stay_executable(self):
        _, _, d = build()
        self.assertTrue(os.access(d / "glab-mr/scripts/mr-review-workflow.sh", os.X_OK))

    def test_stray_and_secret_files_are_not_bundled(self):
        repo = fixture_repo()
        (repo / "glabcfg-test").mkdir()
        (repo / "glabcfg-test/config.yml").write_text("token: x")
        (repo / "glab-x/.env").write_text("GITLAB_TOKEN=x")
        (repo / "glab-x/notes.txt").write_text("x")
        (repo / "glab-x/.hidden.md").write_text("x")
        rc, out, d = build(repo)
        self.assertEqual(rc, 0, out)
        self.assertEqual(bundled(d), {"SKILL.md", "SECURITY.md", "glab-x/SKILL.md"})

    def test_rebuild_removes_stale_files(self):
        repo = fixture_repo()
        _, _, d = build(repo)
        (d / "glab-old").mkdir()
        (d / "glab-old/SKILL.md").write_text("stale")
        subprocess.run(["bash", str(repo / BUILDER), "--root", str(repo), "--output", str(d)],
                       check=True, capture_output=True, timeout=120)
        self.assertFalse((d / "glab-old").exists())

    def test_default_output_inside_root_is_not_bundled_into_itself(self):
        repo = fixture_repo()
        for _ in range(2):
            subprocess.run(["bash", str(repo / BUILDER), "--root", str(repo)],
                           check=True, capture_output=True, timeout=120)
        d = repo / "dist/clawhub/gitlab-cli-skills"
        self.assertEqual(bundled(d), {"SKILL.md", "SECURITY.md", "glab-x/SKILL.md"})

    def test_refuses_to_replace_a_directory_that_is_not_a_bundle(self):
        repo = fixture_repo()
        victim = Path(tempfile.mkdtemp()) / "important"
        victim.mkdir()
        (victim / "keep.txt").write_text("keep")
        result = subprocess.run(["bash", str(repo / BUILDER), "--root", str(repo), "--output", str(victim)],
                                capture_output=True, text=True, timeout=120)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((victim / "keep.txt").is_file())

    def test_broken_link_fails_the_build(self):
        repo = fixture_repo()
        (repo / "glab-x/SKILL.md").write_text("[gone](references/gone.md)")
        rc, out, _ = build(repo)
        self.assertNotEqual(rc, 0)
        self.assertIn("BROKEN_LINK glab-x/SKILL.md: references/gone.md", out)

    def test_merged_claude_build_still_works(self):
        out = Path(tempfile.mkdtemp()) / "claude-skill.zip"
        subprocess.run(["bash", str(ROOT / "scripts/build-claude-skill.sh"), "--output", str(out)],
                       check=True, capture_output=True, timeout=120)
        names = [n for n in zipfile.ZipFile(out).namelist() if not n.endswith("/")]
        self.assertEqual(names, ["gitlab-cli-skills/SKILL.md"])


if __name__ == "__main__":
    unittest.main()
