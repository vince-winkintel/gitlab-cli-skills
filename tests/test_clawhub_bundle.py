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

    def test_wrong_case_link_is_broken_even_on_case_insensitive_filesystems(self):
        rc, out = check({"SKILL.md": "[a](ref.md) [b](Sub/x.md)", "Ref.md": "x", "sub/x.md": "x"})
        self.assertEqual(rc, 1)
        self.assertIn("BROKEN_LINK SKILL.md: ref.md", out)
        self.assertIn("BROKEN_LINK SKILL.md: Sub/x.md", out)

    def test_empty_or_missing_root_skill_is_reported(self):
        rc, out = check({"SKILL.md": "", "glab-x/SKILL.md": "x"})
        self.assertEqual(rc, 1)
        self.assertIn("EMPTY_ROOT_SKILL SKILL.md", out)
        rc, out = check({"glab-x/SKILL.md": "x"})
        self.assertEqual(rc, 1)
        self.assertIn("EMPTY_ROOT_SKILL SKILL.md", out)

    def test_shorter_fence_inside_longer_fence_does_not_close_it(self):
        body = "````text\n```\n````\n[missing](missing.md)\n"
        rc, out = check({"SKILL.md": body})
        self.assertEqual(rc, 1, out)
        self.assertIn("BROKEN_LINK SKILL.md: missing.md", out)

    def test_links_inside_long_and_tilde_fences_are_ignored(self):
        body = ("````md\n```\n[ex](nope.md)\n```\n````\n"
                "~~~\n```\n[ex](nope2.md)\n~~~\n"
                "```\n~~~\n[ex](nope3.md)\n```\n"
                "[real](ref.md)\n")
        rc, out = check({"SKILL.md": body, "ref.md": "x"})
        self.assertEqual(rc, 0, out)
        self.assertIn("OK 2 files, 1 links", out)

    def test_fence_line_with_trailing_text_does_not_close(self):
        body = "```bash\necho\n```not-a-close\n[ex](nope.md)\n```\n[missing](missing.md)\n"
        rc, out = check({"SKILL.md": body})
        self.assertEqual(rc, 1, out)
        self.assertNotIn("nope.md", out)
        self.assertIn("BROKEN_LINK SKILL.md: missing.md", out)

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

    def run_builder(self, repo, output, cwd=None):
        return subprocess.run(["bash", str(repo / BUILDER), "--root", str(repo), "--output", str(output)],
                              capture_output=True, text=True, timeout=120, cwd=cwd)

    def test_refuses_output_that_is_a_source_skill_directory(self):
        for target in ("gitlab-cli-skills", "glab-x"):
            repo = fixture_repo()
            before = (repo / target / "SKILL.md").read_text(encoding="utf-8")
            for output, cwd in ((repo / target, None), (target, repo), (f"./{target}/", repo),
                                (f"glab-x/../{target}", repo)):
                result = self.run_builder(repo, output, cwd)
                self.assertNotEqual(result.returncode, 0, (target, output))
                self.assertEqual((repo / target / "SKILL.md").read_text(encoding="utf-8"), before, (target, output))
            self.assertEqual({p.name for p in (repo / target).iterdir()}, {"SKILL.md"})

    def test_refuses_in_repo_output_outside_dist(self):
        repo = fixture_repo()
        result = self.run_builder(repo, repo / "out")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((repo / "out").exists())

    def test_output_at_dist_itself_does_not_bundle_itself(self):
        repo = fixture_repo()
        for _ in range(2):
            result = self.run_builder(repo, repo / "dist")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(bundled(repo / "dist"), {"SKILL.md", "SECURITY.md", "glab-x/SKILL.md"})

    def test_refuses_to_replace_some_other_skill(self):
        repo = fixture_repo()
        other = Path(tempfile.mkdtemp()) / "other-skill"
        other.mkdir()
        (other / "SKILL.md").write_text("---\nname: other-skill\n---\n")
        result = self.run_builder(repo, other)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((other / "SKILL.md").read_text(), "---\nname: other-skill\n---\n")

    def test_refuses_dot_and_dotdot_outputs(self):
        repo = fixture_repo()
        for output in (".", "..", "glab-x/.."):
            result = self.run_builder(repo, output, cwd=repo / "glab-x")
            self.assertNotEqual(result.returncode, 0, output)
        self.assertTrue((repo / "glab-x/SKILL.md").is_file())
        self.assertTrue((repo / "gitlab-cli-skills/SKILL.md").is_file())

    def test_failed_build_leaves_no_bundle_behind(self):
        repo = fixture_repo()
        (repo / "glab-x/SKILL.md").write_text("[gone](references/gone.md)")
        rc, _, d = build(repo)
        self.assertNotEqual(rc, 0)
        self.assertFalse(d.exists())

    def test_output_path_with_spaces_and_hash(self):
        repo = fixture_repo()
        out = Path(tempfile.mkdtemp()) / "my #1 bundle"
        result = self.run_builder(repo, out)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Done", result.stdout)
        self.assertEqual(bundled(out), {"SKILL.md", "SECURITY.md", "glab-x/SKILL.md"})

    def test_symlinked_policy_or_root_skill_is_rejected(self):
        for rel in ("SECURITY.md", "gitlab-cli-skills/SKILL.md"):
            repo = fixture_repo()
            outside = Path(tempfile.mkdtemp()) / "outside.md"
            outside.write_text("---\nname: gitlab-cli-skills\n---\nOUTSIDE-FILE-CONTENT\n")
            (repo / rel).unlink()
            (repo / rel).symlink_to(outside)
            rc, out, d = build(repo)
            self.assertNotEqual(rc, 0, rel)
            self.assertIn("symlink", out)
            self.assertFalse(d.exists(), rel)

    def test_symlinks_inside_skill_directories_are_not_bundled(self):
        repo = fixture_repo()
        outside = Path(tempfile.mkdtemp())
        (outside / "secret.md").write_text("OUTSIDE-FILE-CONTENT")
        (repo / "glab-x/leak.md").symlink_to(outside / "secret.md")
        (repo / "glab-x/references").symlink_to(outside, target_is_directory=True)
        (repo / "gitlab-cli-skills/references").symlink_to(outside, target_is_directory=True)
        rc, out, d = build(repo)
        self.assertEqual(rc, 0, out)
        self.assertEqual(bundled(d), {"SKILL.md", "SECURITY.md", "glab-x/SKILL.md"})
        self.assertFalse(any("OUTSIDE-FILE-CONTENT" in p.read_text() for p in d.rglob("*") if p.is_file()))

    def test_symlinked_sub_skill_directory_is_not_bundled(self):
        repo = fixture_repo()
        outside = Path(tempfile.mkdtemp()) / "glab-evil"
        outside.mkdir()
        (outside / "SKILL.md").write_text("OUTSIDE-FILE-CONTENT")
        (repo / "glab-evil").symlink_to(outside, target_is_directory=True)
        rc, out, d = build(repo)
        self.assertEqual(rc, 0, out)
        self.assertEqual(bundled(d), {"SKILL.md", "SECURITY.md", "glab-x/SKILL.md"})

    def test_missing_security_md_fails_with_a_clear_message(self):
        repo = fixture_repo()
        (repo / "SECURITY.md").unlink()
        rc, out, d = build(repo)
        self.assertNotEqual(rc, 0)
        self.assertIn("SECURITY.md is missing", out)
        self.assertNotIn("BROKEN_LINK", out)
        self.assertFalse(d.exists())

    def test_git_archive_export_builds_the_bundle(self):
        """A source archive must be able to build the bundle and run this suite's inputs.

        Uses HEAD's content with the working tree's .gitattributes, so it fails
        if a file the build needs is marked export-ignore.
        """
        if not (ROOT / ".git").exists() or shutil.which("git") is None:
            self.skipTest("needs a git checkout to create an archive")
        tmp = Path(tempfile.mkdtemp())
        tarball = tmp / "export.tar"
        subprocess.run(["git", "-C", str(ROOT), "archive", "--worktree-attributes", "-o", str(tarball), "HEAD"],
                       check=True, capture_output=True, timeout=120)
        export = tmp / "export"
        export.mkdir()
        subprocess.run(["tar", "-xf", str(tarball), "-C", str(export)], check=True, timeout=120)
        self.assertTrue((export / "SECURITY.md").is_file(), "SECURITY.md must ship in source archives")
        rc, out, d = build(export)
        self.assertEqual(rc, 0, out)
        self.assertTrue((d / "SECURITY.md").is_file())
        # Repo-only records stay out of both the archive and the bundle.
        for name in ("security-audit-99.md", "security-audit-112.md", "docs"):
            self.assertFalse((export / name).exists(), name)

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
