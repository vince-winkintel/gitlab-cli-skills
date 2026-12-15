---
name: glab-stack
description: Manage stacked merge requests for complex multi-part changes. Use when creating dependent MRs, reordering or syncing a stack, recovering a conflicted reorder, or deleting local stack metadata. Triggers on stack, stacked MRs, dependent MRs, MR stack, stacked changes, stack delete, stack reorder.
---

# glab stack

## Saved branches and MR targets (glab v1.140.0+)

Once a stack has a saved diff, `stack save` requires its last branch. Earlier stack branches, unrelated branches and detached HEAD stop before prompting/staging the new diff. Run `glab stack last` before adding another layer; use `stack amend` for the checked-out layer. A successful save checks out the new last diff. The active stack selection alone is no longer sufficient to save from any branch.

`stack sync` now retargets eligible open MRs to the preceding surviving stack branch, or the base branch for the first diff, after removing merged entries. It checks that the stored MR URL/source branch still match; closed or mismatched MRs are skipped. A missing remote base branch or a non-ancestor preceding local branch skips retargeting with a message; other errors fail. Approve these remote target changes along with existing fetch/rebase/force-push/MR creation effects.

`--skip-mr-retargeting` suppresses only those target updates. `--skip-mr-creation` still allows retargeting existing MRs. `--skip-push` suppresses pushes, MR creation and retargeting but still fetches, calls the API and can rewrite local history; it is not an offline preview. These flags do not bypass review of rewritten branches or authorize hook execution.


Source (glab v1.140.0): [stack_save.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/stack/save/stack_save.go), [stack_sync.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/stack/sync/stack_sync.go), [SKILL.md](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/skills/bundled/assets/glab-stack/SKILL.md).


## Templates for new stack merge requests

Requires glab v1.132.0 or later for the behavior in this section. This is a source-backed summary; retained help captures keep their original immutable version and are not v1.132.0 binary verification.

`stack sync --template <name-or-path>` prepends a template to each new MR description and appends that diff's commit body, separated by a blank line. Existing MR descriptions are not replaced. A name, optionally ending in `.md`, is loaded locally from `.gitlab/merge_request_templates/`; an absolute path or one containing a separator is read as a file. This is local template selection, unlike MR/issue create with a repository override.

`--skip-push` or `--skip-mr-creation` warns and ignores the template, including a missing one. Otherwise template loading fails before sync when missing or unreadable. Review template contents and approve the stack's existing push/rebase/MR changes before sync; the template flag is not a preview mode.

Source: [stack_sync.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/commands/stack/sync/stack_sync.go).

## Non-interactive infer and reorder

Use `glab stack infer --all <base-branch>..HEAD` to include every commit without an editor. Without a TTY, `--all` is required; if creating a stack, also supply `--name`. When a stack is already active, inference still appends to it and ignores `--name`.

Pass every stack branch exactly once, in the desired order, to `glab stack reorder <branch>...` for non-interactive reordering. Do not use invented `--order` or `--yes` flags. Explicit order cannot be combined with `--continue` or `--abort`. This still rebases branches and retargets moved MRs remotely: approve those writes first. It does not push branches; later sync/force-push needs its own approved scope. Existing clean-worktree and conflict-recovery requirements remain in force.

## Worktree-local selection

The current stack selection is tracked per Git worktree. Select and inspect the intended stack from the worktree where you will operate; switching stacks in one worktree does not select that stack in another. Stack data and repository refs can still be shared, so this does not remove the need to review destructive or publishing actions.

## Overview

A stack is a series of small, dependent merge requests delivering one feature. Locally, each diff is one commit on its own branch, based on the preceding diff's branch. Sync creates an MR targeting the preceding branch; the first diff targets the base branch.

Stack selection uses the stack last created or switched to; v1.140.0+ `save` additionally requires its last branch. Inspect that active stack before a mutation. This feature remains experimental. See [references/commands.md](references/commands.md) for historical checksum-verified parent/subcommand help with its original terminology and examples. Current behavior is described in the source-backed sections above.

## Quick start

```bash
glab stack --help
```

## Current behavior

Generated stack branches use `{branch_prefix}-{stack-title}-{hash}`. If `branch_prefix` is unset, glab uses the operating system account username (and removes a Windows domain prefix), falling back to `glab-stack` only when user lookup is unavailable. It does not rely on `$USER`; set `glab config set branch_prefix <value>` when automation requires a stable explicit prefix.

`glab stack infer <revision-range>` creates or appends stack layers from selected commits in a Git revision range. The start of the range must resolve to a branch name, not a relative ref such as `HEAD~5`, because the base branch is recorded in stack metadata.

```bash
# Infer stack layers from commits between main and the current branch
glab stack infer main..HEAD

# Infer from a feature branch that diverged from develop
glab stack infer develop..HEAD

# If no stack is active, create one with a specific name
glab stack infer --name feature-stack main..HEAD
```

When a stack is active, `infer` appends to that stack and ignores `--name`. Inspect the active stack first; use `glab stack create` or `glab stack switch` to select a different destination before inferring unrelated work.

`glab stack sync` supports `--update-base`, `--assignee`, `--label`, `--reviewer`, `--skip-mr-creation`, and `--skip-push`, plus `--template` with glab v1.132.0 or later and `--skip-mr-retargeting` with v1.140.0 or later (see above).

```bash
# Sync stack and rebase onto the latest base branch
glab stack sync --update-base

# Sync/push existing stack work without opening MRs for branches that do not have one yet
glab stack sync --skip-mr-creation

# Fetch and rebase the stack locally without pushing branches or creating MRs
glab stack sync --skip-push

# Sync stack and set MR metadata during submission
glab stack sync --assignee @owner --reviewer @reviewer --label backend

# Multiple reviewers can be repeated or comma-separated
glab stack sync --reviewer user1 --reviewer user2
glab stack sync --reviewer user1,user2
```

Use `--update-base` when the base branch (for example `main`) has moved and you want to rebase the entire stack before pushing.

Use `--skip-mr-creation` when you want to push amended stack branches and clean up merged entries but intentionally avoid opening new merge requests for stack layers that do not have one yet. Diffs whose merge requests are closed are kept in the stack.

Use `--skip-push` when you want to fetch and rebase the stack locally without pushing branches or creating merge requests. This is not an offline mode: glab still fetches from the remote and calls the GitLab API. Review the rewritten local history before a later push.

Use `--assignee`, `--reviewer`, and `--label` when you want `glab stack sync` to submit the stack's merge requests with ownership and routing metadata in the same step.

During stack sync pushes, glab streams Git hook output to stdout/stderr as it runs. Preserve that output in automation logs: a failing pre-push hook is returned as the push error instead of being hidden behind buffered output.

`glab stack switch` can now be run without a stack name to choose interactively from all stacks. Pass the stack name for non-interactive automation.

`glab stack amend` supports `--reword` to update only the stacked commit message without staging files. It cannot be combined with file arguments or `--all`; pass `-m/--message` or `-d/--description`, or let glab open the editor.

```bash
glab stack amend --reword -m "updated commit message"
```

`glab stack amend` and `glab stack save` support `--no-verify` to bypass local `pre-commit` and `commit-msg` hooks for the underlying Git commit. Treat it like `git commit --no-verify`: use only when the skipped hooks are understood and intentionally bypassed.

## Reorder and recovery

`glab stack reorder` without branch arguments opens the current stack order in an editor, rebases each branch onto its new parent, and retargets moved merge requests on GitLab. It does not push branches, but it is a remote-write operation, not a dry run; approve MR target changes before running it. Run `glab stack sync` after reviewing the rewritten history to force-push the rebased branches.

```bash
glab stack reorder

# After resolving a rebase conflict and running git rebase --continue
glab stack reorder --continue

# Restore the original branch order instead
glab stack reorder --abort
```

Do not start another reorder while a reorder rebase is in progress. Resolve and continue, or abort, before retrying. Preserve the conflict and rebase output in automation logs.

## Delete local stack metadata

```bash
# Choose a stack interactively
glab stack delete

# Delete a named stack after confirmation
glab stack delete <stack-name>

# Approved non-interactive deletion
glab stack delete <stack-name> --yes
```

Deletion permanently removes only the stack's local stacked-metadata directory. It does not delete branches, commits, or merge requests. Verify the stack name and repository before `--yes`, then confirm the named directory is absent under `$(git rev-parse --git-common-dir)/stacked/`. This read-only check works for both ordinary checkouts and linked worktrees; `glab stack list` only lists layers in the current stack and cannot verify that a different stack was deleted.

## Subcommands

- `create`: Create and activate a new stack.
- `switch`: Select a different active stack.
- `infer`: Add diffs from a Git revision range to the active stack, or create a stack if none is active.
- `save`: Save changes as a new diff.
- `amend`: Save changes to an existing diff.
- `list`: List all diffs in the active stack.
- `first`: Move to the first diff.
- `last`: Move to the last diff.
- `next`: Move to the next diff.
- `prev`: Move to the previous diff.
- `move`: Move to a specific diff.
- `reorder`: Rebase the reordered diffs and retarget moved MRs on GitLab without pushing branches.
- `sync`: Push the stack and create or update its merge requests, subject to the skip flags above.
- `delete`: Delete local stack metadata, not branches, commits, or MRs.

See [references/commands.md](references/commands.md) for full `--help` output.
