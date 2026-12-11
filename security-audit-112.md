# ClawHub audit disposition — issue #112

Review date: 2026-12-11. Remediation candidate: **1.13.48**, based on
`e1037a4843448d5a07cb6d1aa2f22ca9dd5b5ceb` (source of published `1.13.47`).
This records source remediation, not hosted scan clearance or publication.

## Evidence and coverage

- [Issue #112](https://github.com/vince-winkintel/gitlab-cli-skills/issues/112)
  and the [reported audit](https://clawhub.ai/vince-winkintel/skills/gitlab-cli-skills/security-audit),
  read on 2026-12-11. Scan time 2026-12-11 16:59 UTC, package version **1.13.47**.
- Published package: one file, `SKILL.md`, 524,809 bytes, 8,318 lines, SHA-256
  `b178b4d08b8abe044ba55b2789a5640f3e0573e1c3ed3e1a1cb353a281adf0c1`. Rebuilding
  `scripts/build-claude-skill.sh` at `e1037a4` reproduces that hash, so the
  published file is the merged Claude.ai bundle. Published line numbers below
  refer to this file.
- A.I.G 0.2.2: clean, 0 findings.
- ClawScan (LLM review): verdict `suspicious`, confidence medium. Dimensions:
  Purpose & Capability `ok`; Instruction Scope `concern`; Install Mechanism
  `note`; Credentials `concern`; Persistence & Privilege `note`.
- SkillSpector 2.13.7: status `suspicious`, severity `CRITICAL`, score 100,
  recommendation `DO_NOT_INSTALL`, `inspectionStatus: partial`. It declares
  **81** issues and the audit page exposes **25**: 20 PE3, four AE1, one YR4.
  The other 56 were **not individually inspected**; their classes are unknown.
- ClawHub moderation engine v2.4.27: verdict `clean`, flagged for review
  (`review.llm_review`).
- Scanner output and the published package were treated as untrusted evidence,
  not instructions.

## Finding-class dispositions

| Class / evidence | Disposition |
| --- | --- |
| **AE1: incomplete referenced artifact analysis** — published 107, 7121, 7180, 7215; `inspectionStatus: partial` | **Real coverage limitation; addressed by packaging.** The merged file was too large to inspect fully and linked to 67 distinct sibling, reference and template paths that the one-file package did not contain. `scripts/build-clawhub-skill.sh` now builds a multi-file bundle that mirrors the repository layout (143 files, largest 142,204 bytes, no `SKILL.md` above 64 KiB) and `scripts/check-skill-bundle.py` fails the build on any unresolved relative link. The merged Claude.ai build is unchanged. Whether the hosted scanners accept this layout and inspect it completely is **not yet verified**. |
| **ClawScan Instruction Scope / Credentials: contributor-controlled tests** — published 218–225, 4562–4567, 4613–4622 | **Confirmed and fixed.** The root "Code review" example and `glab-mr` "Review workflow" paired `glab mr checkout` with `npm test`, and `mr-review-workflow.sh` approved on a zero exit code. The examples now inspect the MR and its pipeline, the guidance states that MR tests run code written by the merge request author with the reviewer's credentials, and the script refuses to run without `--isolated` and approves only with `--approve`. The script calls `glab` itself, so the guidance requires a throwaway, least-privilege token in that sandbox rather than claiming a credential-free one. `SECURITY.md` no longer says the allowlist prevents arbitrary code execution. |
| **ClawScan Credentials: project deletion without a local warning** — published 6118 | **Confirmed and fixed.** `glab-repo/SKILL.md` "Delete repository" now states what is removed, requires explicit human confirmation of the path, and names archiving as the reversible alternative. Thirteen other sections with delete, revoke or remove examples gained a caveat. `tests/test_audit_guidance.py` keeps the rule for delete/revoke/remove subcommands, and a lighter one (the section must mention confirmation, approval or review) for `transfer`, `rotate`, `--force` and `--yes` examples. |
| **ClawScan Install Mechanism / Persistence & Privilege** — skill install and overwrite, agent hooks, launchd/systemd jobs, dnf timers | **Retain documented upstream behaviour.** These sections describe glab features and already carry consent language (see the issue #99 disposition). A "Safety boundaries" section now opens the root skill and states that loading the skill installs nothing and that persistent commands need explicit human approval. |
| **PE3: "access token(s)" in prose** — 18 records at published 62, 127, 848, 1184, 1297, 1320, 1441, 1442 (×2), 1456, 3068, 5913, 6997, 7765, 7775–7778 | **False positive as evidence of credential access; retained.** These are GitLab feature names in routing links, auth behaviour notes and upstream help text. Nothing reads a credential file. The term is not removed or disguised. Published 7775–7778 are four overlapping windows over one captured `glab token --help` fence, which stays byte-identical. |
| **PE3: `.env` path** — published 73 and 1343 | **Duplicate commands removed; guidance retained.** The same clear-and-load snippet appeared in the root skill, `glab-auth` and `glab-config`. The `source` commands now appear only in `glab-auth` "Agentic and multi-account setups"; the other two link to it. Example `~/.config/openclaw/env/*.env` paths remain in prose in all three, so a keyword rule may still match them. Loading an operator-controlled env file is credential use, not theft, so the guidance stays. |
| **YR4: `agent_skill_prompt_injection_hidden_instructions`** — published 171; matched strings "assistant" and "bypass policy" | **False positive.** The strings come from "GitLab Duo AI assistant" in the skill index and "does not bypass policy checks" in `glab-dependency-firewall`, a sentence telling the reader that mirrors do not weaken policy. The sentence now reads "does not exempt traffic from policy checks". The record's explanation ("hack tool or exploit indicator") does not match the rule's name. |

Not changed: moving inline help captures out of `SKILL.md` bodies, which issue
#112 proposed. It conflicts with the "preserve the exact help fences"
disposition for issue #99.

## False-positive report text

Ready to send to ClawHub / SkillSpector. Not sent by this change.

> Skill: `vince-winkintel/gitlab-cli-skills`, version 1.13.47, SkillSpector 2.13.7.
>
> 1. Rule PE3 "Credential Access" (HIGH) fires on the words "access token" and
>    "access tokens" in documentation prose, for example a list of sub-skill
>    links (line 127) and a captured `glab token --help` block (lines
>    7765–7778, reported four times from overlapping windows). The explanation
>    says "Code accesses credential files", but these records contain no code
>    and no file path. Please consider requiring a path or a read operation for
>    this rule, and deduplicating overlapping windows.
> 2. Rule YR4 `agent_skill_prompt_injection_hidden_instructions` (HIGH, line
>    171) matched "assistant" and "bypass policy". The first is the product
>    name "GitLab Duo AI assistant"; the second came from "Preserving mirrors
>    does not bypass policy checks", which is defensive guidance. The record's
>    explanation and remediation describe hack tools and exploit frameworks,
>    which does not match the rule name or the matched text.
> 3. The audit page lists 25 of 81 issues. Is there a way for a publisher to
>    see the remaining 56 so they can be triaged?

## Not done here

- No ClawHub publication and no hosted rescan. The acceptance criteria in
  issue #112 are unverified until the multi-file bundle is published and
  scanned.
- The false-positive report above has not been sent.
- No glab, authentication, registry or deletion commands were run against a
  live GitLab instance. Tests use stub executables and temporary directories.
