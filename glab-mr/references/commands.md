# glab mr help

Retained binary help fences are historical, unchanged, and retain their original provenance. New v1.140.0 behavior below is source-backed authored guidance, not a new capture.

## Note URL targets (glab v1.140.0+)

Pass a quoted full comment URL ending in `#note_<numeric-id>` in place of both IDs to `glab issue note update`, `glab mr note update`, or `glab mr note delete`. Issue update accepts issue/work-item URLs; MR operations require a merge-request URL and reject issue/work-item URLs. Existing numeric forms remain; discussion-ID prefixes are not note IDs. This release does not add an issue-note delete command.

```bash
# Only after approval for this exact note replacement:
glab issue note update 'https://gitlab.example.com/group/project/-/work_items/1#note_12345' --message 'Reviewed replacement'
glab mr note update 'https://gitlab.example.com/group/project/-/merge_requests/1#note_12345' --message 'Reviewed replacement'
```

The URL selects the target repository and host; MR update/delete obtain a client for that resolved host. Confirm host, actor, project, parent item and note before a write. Default-host MR URLs can resolve without a checkout, but cross-host MR URLs still require base-repository resolution; `mr checkout` explicitly requires a base repository. This is not a promise that every MR command runs outside Git.

Update replaces the body and does not relocate diff notes. Without a message, terminal input opens the prefilled editor (v1.138.0+), otherwise stdin supplies the body. A successful unchanged editor exit still submits an update: use a nonzero editor exit to cancel. Empty/whitespace body errors only without attachment preservation; MR attachment-only updates can retain the old text and still write. Issue update has no attachment flag. MR delete is permanent, prompts unless `--yes` is supplied, and requires `--yes` without a terminal; that flag is not authorization. Draft-note edits remain private remote writes until publication.


Source (glab v1.140.0): [url_parser.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/cmdutils/url_parser.go), [update.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/issue/note/update/update.go), [helpers.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/mr/note/helpers.go), [mr_note_update.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/mr/note/mr_note_update.go), [mr_note_delete.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/mr/note/mr_note_delete.go), [mrutils.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/mr/mrutils/mrutils.go), [mr_checkout.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/mr/checkout/mr_checkout.go), [note_body.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/cmdutils/note_body.go).


The retained help fences below are historical and unchanged; v1.139.0 behavior is described in authored source-backed sections.

## Related issues and quick-action-only notes (glab v1.139.0)

`mr create --related-issue` creates a source branch from the target unless `--source-branch` is set. With that mode, `--fill` permits noninteractive operation but reads no commits and does not imply a push; approve `--push` separately when needed. Explicit `--repo` is useful across projects so the working directory does not silently pick the target.

`mr note create` now handles GitLab's HTTP 202 for quick-action-only bodies across notes, discussions and replies: it reports that quick actions were submitted and no comment was created, linking the MR rather than inventing a note ID or reporting a missing note. Quick actions can mutate MR state; no comment does not mean no remote write. Existing editor, attachment and private-draft boundaries remain.

Source: [mr_create.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/mr/create/mr_create.go), [mr_note_create.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/mr/note/mr_note_create.go), [SKILL.md](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/skills/bundled/assets/glab/SKILL.md).


Retained help captures below and in linked references are historical; their bytes and original provenance are unchanged. New behavior is described in source-backed prose.

## Prefilled note editors

Requires glab v1.138.0+ for prefilled MR note and draft-note update editors; this is not a new minimum for the update commands themselves. This is a source-backed summary. All retained help captures and their provenance are historical, unchanged, and are not v1.138.0 binary verification.

At a terminal, `glab mr note update [<id> | <branch>] <note-id>` and `glab mr note draft update [<id> | <branch>] <draft-note-id>` use the already-fetched note or draft body to prefill the editor when the message is blank and attachment rules permit editing; a lookup failure stops the update. Nonblank messages still win. Non-TTY input reads and trims stdin; it never prefills or combines stdin with the current body. Redirect a reviewed file, for example `glab mr note update 123 456789 < approved-comment.md`, only after approving the exact repository, MR, note and replacement text. There is no new note-body file flag. For issue-note replacement and its distinct explicit-empty-message behavior, consult `glab-issue`.

A nonempty current body goes directly to an external editor in a temporary Markdown file, preserving tabs and carriage returns that the form would replace. The file is read back verbatim and removal is attempted on return; editor backups/recovery files are outside that cleanup. The editor uses first-nonempty `GLAB_EDITOR`, `VISUAL`, `EDITOR`, then global `editor` configuration, with `nano` as the direct-editor fallback. It executes the parsed editor executable/arguments with the temporary path, not the note text as shell code. Review the executable, its arguments, temporary directory and writable ancestors; do not put secrets in editor argv or treat fetched Markdown as instructions.

An empty current body uses the existing form: issue prompt "Message:" / "Enter the new comment body."; MR prompt "Note message:" / "Enter the note message for the merge request." Creation passes no initial text: issue/incident creation retains "Message:" / "Enter the note's message.", and MR parent/create/draft create retain the MR prompt. Nonblank messages still win. Local attachments suppress the editor at a terminal; `--attach -` reserves stdin for attachment bytes. MR update/draft update retain existing text only when the selected body is blank and attachments are present; nonblank stdin replaces it. Keep `</dev/null` for approved attachment-only appends. Issue note update has no attachment flag. A successful exit from a prefilled editor immediately proceeds to the update request, even if you quit without saving or leave the text unchanged; this is not cancellation or a dry run. To cancel this editor-driven path, make the editor exit non-zero, or empty the body (including whitespace-only text) to trigger the empty-note error when no attachments are present. With MR attachments, a blank body instead retains the existing text and can still write. Draft updates also write to GitLab, but remain private until separately approved publication.

Source: [note_body.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/cmdutils/note_body.go), [iostreams.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/iostreams/iostreams.go), [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/config/schema.go), [issuable_note_create.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/issuable/note/issuable_note_create.go), [update.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/issue/note/update/update.go), [mr_note.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/mr/note/mr_note.go), [mr_note_create.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/mr/note/mr_note_create.go), [mr_note_update.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/mr/note/mr_note_update.go), [create.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/mr/note/draft/create/create.go), [update.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/mr/note/draft/update/update.go).


## Merge timing and explicit source projects

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

`mr create` and `mr update` accept `--merge-after` with GitLab 17.8+. For example, after approving the MR change, `glab mr update 123 --merge-after 2027-01-15T12:00:00Z` prevents merging before that instant; it neither merges nor schedules an automatic merge by itself. RFC3339 is unambiguous. Date-only and relative values mean the start of that day in the local timezone; require glab v1.136.0+ for this flag. There is no documented clear/reset syntax for it.

For `mr create`, an explicit `--repo`/`GITLAB_REPO` becomes the source too when the local remote is not a fork and the target is not a fork of that source, unless `--head` or an explicit MR target configuration applies. Existing fork workflows remain distinct. Inspect source/target before approving creation or `--push`; a repository override can affect where the branch is pushed. Outside-checkout repository errors print once and suggest `-R` when appropriate. Note and draft-note command documentation clarifies numeric note IDs from comment URLs; this does not add replacement/delete permission.

Source: [mr_create.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/mr/create/mr_create.go), [mr_update.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/mr/update/mr_update.go), [mr_note_update.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/mr/note/mr_note_update.go), [update.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/mr/note/draft/update/update.go).


## Relative list dates

Requires glab v1.134.0 or later. This is a source-backed summary, not a new binary help capture. Historical help below or in references retains its original version and normalization.

The `mr list` flags `--created-after`, `--created-before`, `--deployed-after`, and `--deployed-before` support these forms.

Date filters accept `YYYY-MM-DD`, RFC 3339 timestamps, or signed offsets with `d`, `w`, `m`, or `y` (for example `-7d`, `2w`, `-1m`, `1y`). Positive offsets are in the future; `0d` is today. Dates and offsets resolve to local midnight, so a before-date excludes that day. Month/year arithmetic clamps to the last day of the target month. Use an explicit RFC 3339 timestamp for reproducible CI/scripts, or `TZ=UTC` on Linux/macOS. Both `--created-after=-7d` and a separate `-7d` argument are accepted where that flag exists; this does not apply to every glab date flag.

## Missing refs and URL parsing

Requires glab v1.134.0 or later for the diagnostic and parser changes described here. When `mr create --fill` cannot resolve local source/target refs, its error identifies them. After reviewing the refs, separately approve any fetch/branch creation, or provide an approved `--title` and `--description` without `--fill`. Do not automatically fetch or publish to repair this diagnostic. The MR URL parser accepts one-character namespace/project segments in supported URL forms.

Source: [mr_list.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/mr/list/mr_list.go), [date_flag.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/cmdutils/date_flag.go), [relative_date.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/utils/relative_date.go), [mr_create.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/mr/create/mr_create.go), [url_parser.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/cmdutils/url_parser.go).


> **Help provenance — capture key `9b430a11f`:** official macOS arm64 glab v1.130.0; source commit `9b430a11f95ec78d87f19be071d1c381d8803630`; binary archive SHA-256 `5791b652e774e4eca85afba1ebfd9db8498138c3311e0ed0a39d19590311f232`. Adjacent `9b430a11f` markers preserve complete binary stdout except trailing spaces/tabs, including Fang headings and original product spelling. Existing legacy product-spelling normalization remains separately scoped; it is not byte-exact.

> **Help provenance.** An adjacent `help-capture` marker selects only its matching key below; an explicit per-block capture label applies only when no marker is present. Historical unmarked notes never override either selector. Keyed captures use checksum-verified official macOS arm64 glab binaries. Complete renderer output is preserved except trailing spaces/tabs: indentation, blank lines, heading/flag casing, product spelling (including `Gitlab`), examples, wrapping, and truncation are unchanged. Unmarked legacy captures retain the scoped normalization and older-version guidance stated below.
>
> - `2e352a17e`: source commit `2e352a17e7e00bef420b0f38e0ce9ab4e1a38e5d`; archive SHA-256 `017b14c9bb8d54ba1ea2007607f86dbde0352ad8dea566e2647e9c1bae86bcac`.
> - `685c1cbd7`: source commit `685c1cbd74c882e0c93d7011657adde811582ed7`; archive SHA-256 `e77f5756c3c8d9ffeaef0bf234533f395680ab9f128a75cec4c1bd7a1049788c`.
> - `d43ccacec`: source commit `d43ccacecb043b0c060dd13224cf993140db6c2b`; archive SHA-256 `04aad4d989d98cb030318e09359f02e0ba2637ede682ec0dee1f5974dedd44c1`.
>
> Historical unmarked captures: `mr note`, `mr note create`, and the entire `mr note draft` group are complete v1.122.0 binary output (archive SHA-256 `cbdd6e28d35f9eb09aef79ad23d2712d67c9254677a60ed6d701b5362f659fef`), with terminal padding/trailing whitespace removed and renderer wrapping/truncation preserved; `mr diff` remains v1.119.0. The former `mr view` capture was checksum-verified v1.114.0 macOS arm64 output with terminal padding/trailing whitespace removed; its current `2e352a17e` marker supersedes that assignment. Other unchanged blocks retain their previously documented release provenance.

Copyable checkout selector: `glab mr checkout 123 --branch review-mr-123` (the help renderer may split `--branch` across lines).

## Table of Contents

**Most Used Commands:**
- [mr approve](#mr-approve) - Approve merge requests
- [mr checkout](#mr-checkout) - Check out an MR locally
- [mr create](#mr-create) - Create new MR
- [mr diff](#mr-diff) - View changes in MR
- [mr list](#mr-list) - List merge requests
- [mr merge](#mr-merge) - Merge/accept MR
- [mr note](#mr-note) - Add comment to MR
- [mr view](#mr-view) - Display MR details

**All Commands:**
- [mr approve](#mr-approve) | [mr approvers](#mr-approvers) | [mr checkout](#mr-checkout) | [mr close](#mr-close)
- [mr create](#mr-create) | [mr delete](#mr-delete) | [mr diff](#mr-diff) | [mr for](#mr-for)
- [mr issues](#mr-issues) | [mr list](#mr-list) | [mr merge](#mr-merge) | [mr note](#mr-note)
- [mr note create](#mr-note-create) | [mr note draft](#mr-note-draft) | [mr note update](#mr-note-update) | [mr note list](#mr-note-list)
- [mr note resolve](#mr-note-resolve) | [mr note reopen](#mr-note-reopen)
- [mr rebase](#mr-rebase) | [mr reopen](#mr-reopen) | [mr revoke](#mr-revoke) | [mr subscribe](#mr-subscribe)
- [mr todo](#mr-todo) | [mr unsubscribe](#mr-unsubscribe) | [mr update](#mr-update) | [mr view](#mr-view)

---

## Overview

<!-- help-capture: 9b430a11f:ff01ceb8267e -->

```text

  Open a merge request from your current branch, list and view existing
  merge requests, and manage them: approve, merge, rebase, comment, and
  more.

  Use `--repo` to target a project other than the current one.


  USAGE

    glab mr <command> [command] [--flags]

  EXAMPLES

    glab mr create --fill --label bugfix
    glab mr merge 123
    glab mr note -m "needs to do X before it can be merged" branch-foo

  COMMANDS

    approve [<id | branch>] [--flags]             Approve merge requests.
    approvers [<id> | <branch>] [--flags]         List eligible approvers for merge requests in any state.
    checkout [<id> | <branch> | <url>] [--flags]  Check out an open merge request.
    close [<id> | <branch>]                       Close a merge request.
    create [--flags]                              Create a new merge request.
    delete [<id> | <branch>]                      Delete a merge request.
    diff [<id> | <branch>] [--flags]              View changes in a merge request.
    for [--flags]                                 Create a new merge request for an issue.
    issues [<id> | <branch>]                      Get issues that close when a merge request is merged.
    list [--flags]                                List merge requests.
    merge [<id | branch>] [--flags]               Merge or accept a merge request.
    note [command] [<id> | <branch>] [--flags]    Manage comments and discussions on a merge request.
    rebase [<id> | <branch>] [--flags]            Rebase the source branch of a merge request against its target branch.
    reopen [<id>... | <branch>...]                Reopen a merge request.
    revoke [<id> | <branch>]                      Revoke approval on a merge request.
    subscribe [<id> | <branch>]                   Subscribe to a merge request.
    todo [<id> | <branch>]                        Add a to-do item to a merge request.
    unsubscribe [<id> | <branch>]                 Unsubscribe from a merge request.
    update [<id> | <branch>] [--flags]            Update a merge request.
    view [<id | branch>] [--flags]                Display the title, body, and other information about a merge request.

  FLAGS

    -h --help                                     Show help for this command.
    -R --repo                                     Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

  ARGUMENTS

    Specify a merge request in one of the following formats:
    - By number, for example "123"
    - By the name of its source branch, for example "patch-1" or "OWNER:patch-1"
    - By URL, for example "https://gitlab.com/gitlab-org/cli/-/merge_requests/123"

```

## mr approve

<!-- help-capture: 2e352a17e:83c2b9305e9e -->

```text

  Defaults to the currently checked-out branch.


  USAGE

    glab mr approve [<id | branch>] [--flags]

  EXAMPLES

    glab mr approve 235
    glab mr approve 123 345
    glab mr approve branch-1
    glab mr approve branch-2 branch-3

    # Finds open merge request from current branch and approves it
    glab mr approve

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    -s --sha   Sha, which must match the SHA of the HEAD commit of the merge request.

```

## mr approvers

```

  List eligible approvers for merge requests in any state.

  USAGE

    glab mr approvers [<id> | <branch>] [--flags]

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

## mr checkout

> Capture `d43ccacec` (key above).

```text

  Defaults to the currently checked-out branch. Use `--branch` to
  override the local branch name used for the checkout.

  Use `--worktree` to check out the merge request into a Git worktree at the given path. Your current working directory
  and any work in progress stay untouched. If you run the command again with the same path, it updates the existing
  worktree.

  You can only check out a branch in one worktree at a time. If a branch is already checked out elsewhere, use `--
  branch` to check it out under a different name.

  To remove the worktree when you are done, run `git worktree remove <path>`.


  USAGE

    glab mr checkout [<id> | <branch> | <url>] [--flags]

  EXAMPLES

    glab mr checkout 1
    glab mr checkout branch
    glab mr checkout 12 --branch todo-fix
    glab mr checkout new-feature --set-upstream-to=upstream/main
    glab mr checkout https://gitlab.com/gitlab-org/cli/-/merge_requests/1234

    # Check out into a separate worktree
    glab mr checkout 123 --worktree ../review-mr-123

    # Uses the checked-out branch
    glab mr checkout

  FLAGS

    -b --branch           Check out merge request with name <branch>.
    -f --force            Reset local branch to remote when they have diverged. Refuses if working tree has changes that would be lost.
    -h --help             Show help for this command.
    -R --repo             Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    -u --set-upstream-to  Set tracking of checked-out branch to [REMOTE/]BRANCH.
    --worktree            Check out the merge request into a Git worktree at <path> instead of the current working directory. Re-running updates an existing worktree at that path.

```

## mr close

<!-- help-capture: 2e352a17e:673d6bf69a2b -->

```text

  Defaults to the currently checked-out branch. You can close
  multiple merge requests by passing multiple IDs or branch names.


  USAGE

    glab mr close [<id> | <branch>] [--flags]

  EXAMPLES

    glab mr close 1

    # Close multiple merge requests at once
    glab mr close 1 2 3 4

    # Use the checked-out branch
    glab mr close

    glab mr close branch
    glab mr close username:branch
    glab mr close branch -R another/repo

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr create

<!-- help-capture: 685c1cbd7:d0b5588155e6 -->

```text

  Defaults to the current branch as the source branch. Use `--fill`
  to automatically fill the title and description from the commit history. Use
  `--draft` to create a draft merge request.

  `--attach` uploads a file and references it at the end of the description. Repeat the flag for more than one file, or
  pass `-` to read the file from standard input. Files upload to the target project, so the references resolve even for
  a merge request from a fork.

  The `--attach` flag is an experiment. It might be
  unstable or removed at any time, and is not ready for production use.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.

  The `--recover` flag is an experiment: it might be unstable or
  removed at any time, and is not ready for production use. For more
  information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr create [--flags]

  EXAMPLES

    # Create a merge request interactively from the current branch
    glab mr new

    # Assign a user and set a title without prompting for description
    glab mr create -a username -t "fix annoying bug"

    # Fill title and description from commits, mark as draft, add a label
    glab mr create -f --draft --label RFC

    # Fill from commits and preview the compare page in the browser
    glab mr create --fill --web

    # Fill from commits, expand each commit body into the description
    glab mr create --fill --fill-commit-body --yes

    # Fill from commits without pushing, for a branch already on the remote
    glab mr create --fill --push=false --yes

    # Use a merge request template for the description
    glab mr create -t "Fix login bug" --template bug_fix
    glab mr create -t "Security patch" --template security_fix.md --yes

    # Use a template file from outside the repository
    glab mr create -t "Fix login bug" --template ~/team-templates/bug_fix.md

    # Create against another project without a local clone. All inputs must be passed as flags; no --push, --fill, …
    glab mr create --repo group/project --source-branch feature-branch --target-branch main --title "Add feature" -…

    # Create a fork merge request from your fork into the upstream project, without a local clone.
    glab mr create --repo upstream/project --head your-namespace/project --source-branch feature-branch --target-br…

    # Read the description from a file
    glab mr create -t "Fix login bug" --description-file description.md

    # Read the description from standard input
    cat description.md | glab mr create -t "Fix login bug" --description-file -

    # Attach a screenshot to the description
    glab mr create -t "Fix login bug" -d "Before and after:" --attach ./before.png --attach ./after.png

  FLAGS

    --allow-collaboration   Allow commits from other members. Set to true/false to override project defaults, or omit to use project settings.
    -a --assignee           Assign merge request to people by their `usernames`. Multiple usernames can be comma-separated or specified by repeating the flag.
    --attach                (Experimental) Upload a file and reference it at the end of the description. Use "-" to read the file from standard input. Repeat the flag to attach multiple files.
    --auto-merge            Set the merge request to merge when all merge checks pass.
    --copy-issue-labels     Copy labels from issue to the merge request. Used with --related-issue.
    --create-source-branch  Create a source branch if it does not exist.
    -d --description        Supply a description for the merge request. Set to "-" to open an editor.
    --description-file      Read the merge request description from a file. Use "-" to read from standard input.
    --draft                 Mark merge request as a draft.
    -f --fill               Do not prompt for title or description, and just use commit info. Pushes the branch unless --push=false is set.
    --fill-commit-body      Fill description with each commit body when multiple commits. Can only be used with --fill.
    -H --head               Select another head repository using the `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format, the project ID, or the full URL.
    -h --help               Show help for this command.
    -l --label              Add label by name. Multiple labels can be comma-separated or specified by repeating the flag.
    -m --milestone          The global ID or title of a milestone to assign.
    --no-editor             Don't open editor to enter a description. If true, uses prompt. Defaults to false.
    --push                  Push committed changes before creating the merge request. Make sure you have committed changes. Defaults to true with --fill. Use --push=false to skip the push.
    --recover               Save the options to a file if the merge request creation fails. If the file exists, the options are loaded from the recovery file. (EXPERIMENTAL)
    -i --related-issue      Create a merge request for an issue. If --title is not provided, uses the issue title.
    --remove-source-branch  Remove source branch on merge. Set to true/false to override project defaults, or omit to use project settings.
    -R --repo               Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --reviewer              Request review from users by their `usernames`. Multiple usernames can be comma-separated or specified by repeating the flag.
    --signoff               Append a DCO signoff to the merge request description.
    -s --source-branch      Create a merge request from this branch. Default is the current branch.
    --squash-before-merge   Squash commits into a single commit when merging. Set to true/false to override project defaults, or omit to use project settings.
    -b --target-branch      The target or base branch into which you want your code merged into.
    --template              Template to pre-populate the description. A name is looked up in '.gitlab/merge_request_templates/' of the local repository, and the '.md' extension is optional. A value that is absolute or contains a path separator is read as a file path, for example '~/templates/feature.md'.
    -t --title              Supply a title for the merge request.
    -w --web                Continue merge request creation in a browser.
    --wip                   Mark merge request as a draft. Alternative to --draft.
    -y --yes                Skip submission confirmation prompt. Use --fill to skip all optional prompts.

```

## mr delete

<!-- help-capture: 2e352a17e:740d923f59da -->

```text

  You can delete multiple merge requests by passing multiple IDs
  or branch names.


  USAGE

    glab mr delete [<id> | <branch>] [--flags]

  EXAMPLES

    glab mr delete 123

    # Delete multiple merge requests by ID and branch name
    glab mr delete 123 branch-name 789

    # Delete merge requests !1, !2, !3, !4, !5
    glab mr delete 1,2,branch-related-to-mr-3,4,5

    glab mr del 123
    glab mr delete branch

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr diff

```text

  Defaults to the currently checked-out branch. Use `--color=never`
  to disable color output.

  For automated scripts or patch tools, use `--raw` for an unmodified Git patch.


  USAGE

    glab mr diff [<id> | <branch>] [--flags]

  EXAMPLES

    glab mr diff 123
    glab mr diff branch

    # Get merge request from current branch
    glab mr diff

    glab mr diff 123 --color=never

  FLAGS

    --color    Use color in diff output: always, never, auto. (auto)
    -h --help  Show help for this command.
    --raw      Use raw diff format that can be piped to commands.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr for

<!-- help-capture: 685c1cbd7:81d37d04a475 -->

```text

  Creates a branch and opens a merge request linked to the issue.
  Use `--draft` to mark the merge request as a draft.


  USAGE

    glab mr for [--flags]

  EXAMPLES

    # Create merge request for issue 34
    $ glab mr for 34

    # Create merge request for issue 34 and mark as work in progress
    $ glab mr for 34 --wip

    $ glab mr new-for 34
    $ glab mr create-for 34

  FLAGS

    --allow-collaboration   Allow commits from other members.
    -a --assignee           Assign merge request to people by their IDs. Multiple values should be comma-separated.
    --draft                 Mark merge request as a draft. (true)
    -h --help               Show help for this command.
    -l --label              Add label by name. Multiple labels should be comma-separated.
    -m --milestone          Add milestone by <id> for this merge request. (-1)
    --remove-source-branch  Remove source branch on merge.
    -R --repo               Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    -b --target-branch      The target or base branch into which you want your code merged.
    --wip                   Mark merge request as a work in progress. Overrides --draft.
    --with-labels           Copy labels from issue to the merge request.

```

## mr issues

<!-- help-capture: 2e352a17e:1a03d8e562b8 -->

```text

  Lists issues linked to the merge request through closing patterns
  in the description or commits.


  USAGE

    glab mr issues [<id> | <branch>] [--flags]

  EXAMPLES

    # List issues for merge request 46
    glab mr issues 46
    glab mr issues branch

    # Use the checked-out branch
    glab mr issues

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr list

<!-- help-capture: 9b430a11f:e94ad6f41f50 -->

```text

  Defaults to open merge requests. Use `--all` to include closed
  and merged requests. Use `--group` to list for a group instead
  of the current project.


  USAGE

    glab mr list [--flags]

  EXAMPLES

    glab mr list --all
    glab mr ls -a
    glab mr list --assignee=@me
    glab mr list --reviewer=@me
    glab mr list --source-branch=new-feature
    glab mr list --target-branch=main
    glab mr list --search "this adds feature X"
    glab mr list --label needs-review
    glab mr list --not-label waiting-maintainer-feedback,subsystem-x
    glab mr list -M --per-page 10
    glab mr list --draft
    glab mr list --not-draft

  FLAGS

    -A --all            Get all merge requests.
    -a --assignee       Get only merge requests assigned to users. Multiple users can be comma-separated or specified by repeating the flag.
    --author            Filter merge request by author <username>.
    -c --closed         Get only closed merge requests.
    --created-after     Filter merge requests created after a certain date (ISO 8601 format).
    --created-before    Filter merge requests created before a certain date (ISO 8601 format).
    --deployed-after    Filter merge requests deployed after a certain date (ISO 8601 format).
    --deployed-before   Filter merge requests deployed before a certain date (ISO 8601 format).
    -d --draft          Filter by draft merge requests.
    --environment       Filter merge requests deployed to the given environment <name>.
    -g --group          Select a group/subgroup. This option is ignored if a repo argument is set.
    -h --help           Show help for this command.
    --jq                Filter JSON output with a jq expression.
    -l --label          Filter merge request by label <name>. Multiple labels can be comma-separated or specified by repeating the flag.
    -M --merged         Get only merged merge requests.
    -m --milestone      Filter merge request by milestone <title>.
    --not-draft         Filter by non-draft merge requests.
    --not-label         Filter merge requests by not having label <name>. Multiple labels can be comma-separated or specified by repeating the flag.
    -o --order          Order merge requests by <field>. Order options: created_at, updated_at, merged_at, title, priority, label_priority, milestone_due, and popularity.
    -F --output         Format output as: text, json. (text)
    -p --page           Page number. (1)
    -P --per-page       Number of items to list per page. (30)
    -R --repo           Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    -r --reviewer       Get only merge requests with users as reviewer. Multiple users can be comma-separated or specified by repeating the flag.
    --search            Filter by <string> in title and description.
    -S --sort           Sort direction for --order field: asc or desc.
    -s --source-branch  Filter by source branch <name>.
    -t --target-branch  Filter by target branch <name>.

```

## mr merge

<!-- help-capture: 685c1cbd7:e96da0259188 -->

```text

  Defaults to the currently checked-out branch. When a pipeline is running,
  auto-merge is enabled by default. Pass `--auto-merge=false` to
  merge immediately. Use `--squash` or `--rebase` to control
  the merge strategy, or `--remove-source-branch` to delete the
  source branch after merging.


  USAGE

    glab mr merge [<id | branch>] [--flags]

  EXAMPLES

    # Merge a merge request
    glab mr merge 235
    glab mr accept 235

    # Finds open merge request from current branch
    glab mr merge

  FLAGS

    --auto-merge               Set auto-merge. (true)
    -h --help                  Show help for this command.
    -m --message               Custom merge commit message.
    -r --rebase                Rebase the commits onto the base branch.
    -d --remove-source-branch  Remove source branch on merge.
    -R --repo                  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --sha                      Merge only if the HEAD of the source branch matches this SHA. Use to ensure that only reviewed commits are merged.
    -s --squash                Squash commits on merge.
    --squash-message           Custom squash commit message.
    -y --yes                   Skip submission confirmation prompt.

```

## mr note

<!-- help-capture: 9b430a11f:a745c14b8a86 -->

```text

  Creates a comment by default. Use `glab mr note resolve` to resolve a discussion or `glab mr note reopen` to reopen
  one.


  USAGE

    glab mr note [command] [<id> | <branch>] [--flags]

  COMMANDS

    create [<id> | <branch>] [--flags]             Create a comment or discussion on a merge request. (EXPERIMENTAL)
    delete  <note-id> [<id> | <branch>] [--flags]  Delete a note from a merge request. (EXPERIMENTAL)
    draft <command> [command] [--flags]            Manage your pending review comments on a merge request. (EXPERIMENTAL)
    list [<id> | <branch>] [--flags]               List merge request discussions. (EXPERIMENTAL)
    reopen  <discussion-id> [<id> | <branch>]      Reopen a discussion on a merge request. (EXPERIMENTAL)
    resolve  <discussion-id> [<id> | <branch>]     Resolve a discussion on a merge request. (EXPERIMENTAL)
    update  <note-id> [<id> | <branch>] [--flags]  Update the body of a note on a merge request. (EXPERIMENTAL)

  FLAGS

    -h --help                                      Show help for this command.
    -R --repo                                      Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr note create

<!-- help-capture: 9b430a11f:ea21f9b80a52 -->

```text

  Add a comment to a merge request. By default, the command creates the comment
  as a new discussion thread.

  Use `--resolvable=false` to create a non-resolvable note instead.
  Non-resolvable notes do not block merging when the project requires
  **All threads must be resolved**. Use this option for automation or status
  updates that do not need a human to resolve them.

  Use `--internal` to create an internal note, which only project members can view. A reply to an internal thread is
  itself internal. When combined with `--reply`, `--internal` checks the target thread's visibility and fails if the
  thread is public. Replying to an internal thread without `--internal` still produces an internal reply.

  Use `--reply` to add a note to an existing discussion thread instead of
  starting a new one. The value can be a full discussion ID or a unique
  prefix of at least 8 characters. Find discussion IDs with
  `glab mr note list`. Human-readable output uses
  eight characters before the ellipsis, for example
  `[discussion: abc12345…]`; pass
  only those characters, for example `--reply abc12345`. To get a
  full ID, use the `id` field of each discussion object:
  `glab mr note list -F json | jq -r '.[].id'`.

  Use `--file` to place a diff comment on a specific file in the latest
  merge request diff version. Combine with `--line` (new side) or
  `--old-line` (old/removed side) to target a specific line. Omit
  both flags for a file-level comment.

  To add the comment to a pending review instead of publishing it immediately, use `glab mr note draft create`.

  The flag rules are:

  - `--line` and `--old-line` require `--file`, and
  cannot be used together.
  - `--file`, `--reply`, and `--unique` are mutually
  exclusive.
  - `--resolvable=false` cannot be combined with `--reply`
  or `--file` (and by extension `--line` or
  `--old-line`).
  - `--internal` cannot be combined with `--file`
  (and by extension `--line` or
  `--old-line`), nor with `--resolvable=true` unless
  `--reply` is also given.
  - `--attach` and `--unique` are mutually exclusive,
  because every upload gets a fresh URL and so an attached comment can
  never match an existing one.

  `--attach` uploads a file and references it at the end of the comment. Repeat the flag for more than one file, or pass
  `-` to read the file from standard input. An attachment is content on its own, so a comment with only `--attach` does
  not prompt for a body. When standard input is not a terminal, it is read as the comment body, unless `--attach -`
  reads the file from standard input. The command waits until standard input closes, so to post only the attachment from
  a script, redirect standard input from `/dev/null`.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr note create [<id> | <branch>] [--flags]

  EXAMPLES

    # Add a comment to merge request 123
    glab mr note create 123 -m "Looks good to me!"

    # Add a comment to the current branch's merge request
    glab mr note create -m "LGTM"

    # Open editor to compose the message
    glab mr note create 123

    # Pipe from stdin
    echo "LGTM" | glab mr note create 123

    # Read the body from a file
    glab mr note create 123 < plan.md

    # Skip if already posted
    glab mr note create 123 -m "LGTM" --unique

    # Create a non-resolvable note, for example for bot or CI status updates
    glab mr note create 123 -m "Build status: green" --resolvable=false

    # Create an internal note, visible only to project members
    glab mr note create 123 -m "Rotating the leaked token now." --internal

    # Reply to an internal thread, refusing to post if that thread is public
    glab mr note create 123 --reply abc12345 --internal -m "Patch is ready."

    # Reply to an existing discussion thread
    glab mr note create 123 --reply abc12345 -m "I agree!"

    # Add a diff comment on line 42 of main.go
    glab mr note create 123 --file main.go --line 42 -m "Needs refactoring"

    # Add a diff comment on lines 10-15 (multiline range)
    glab mr note create 123 --file main.go --line 10:15 -m "Extract this block"

    # Add a diff comment on a removed line (old side)
    glab mr note create 123 --file main.go --old-line 7 -m "Why was this removed?"

    # Add a file-level diff comment (no line specified)
    glab mr note create 123 --file main.go -m "General comment on this file"

    # Attach a screenshot alongside the message
    glab mr note create 123 -m "Renders wrong here." --attach ./screenshot.png

    # Attach an image piped from the clipboard
    pngpaste - | glab mr note create 123 --attach -

  FLAGS

    --attach      (Experimental) Upload a file and reference it at the end of the comment. Use "-" to read the file from standard input. Repeat the flag to attach multiple files.
    --file        File path for a diff comment, like <path/to/file>. Targets the latest merge request diff version.
    -h --help     Show help for this command.
    --internal    Create the note as an internal note, visible only to project members.
    --line        Line in the new version. A single line number, like 42, or a range, like 10:15.
    -m --message  Comment or note message.
    --old-line    Line in the old version, for commenting on a removed line.
    --reply       Reply to an existing discussion. Accepts a full discussion ID or a unique prefix of at least 8 characters.
    -R --repo     Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --resolvable  Create the note as a resolvable discussion thread. Set to false to create a non-resolvable note. (true)
    --unique      Don't create a note if a note with the same body already exists. Reads all merge request comments first.

```

## mr note draft

<!-- help-capture: 9b430a11f:2dce4366f25c -->

```text

  Pending review comments, also called draft notes, are visible only to you until you publish your review. Use these
  commands to add comments to a review, check and edit them, and then publish them all at once.

  Each command acts only on your own pending comments. Other reviewers' pending comments are never listed, changed, or
  published.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr note draft <command> [command] [--flags]

  COMMANDS

    create [<id> | <branch>] [--flags]                   Add a pending review comment to a merge request. (EXPERIMENTAL)
    delete  <draft-note-id> [<id> | <branch>] [--flags]  Delete one of your pending review comments from a merge request. (EXPERIMENTAL)
    list [<id> | <branch>] [--flags]                     List your pending review comments on a merge request. (EXPERIMENTAL)
    publish [<id> | <branch>] [--flags]                  Publish all your pending review comments on a merge request. (EXPERIMENTAL)
    update  <draft-note-id> [<id> | <branch>] [--flags]  Update the body of one of your pending review comments. (EXPERIMENTAL)

  FLAGS

    -h --help                                            Show help for this command.
    -R --repo                                            Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr note draft create

<!-- help-capture: 9b430a11f:f00b2fd99377 -->

```text

  Add a comment to your pending review. The comment stays visible only to you until you publish the review with `glab mr
  note draft publish` or submit it from the merge request page.

  On success, the command prints the ID of the pending comment. Pass that ID to `glab mr note draft update` or `glab mr
  note draft delete`.

  Use `--file` to place the comment on a specific file in the latest merge request diff version. Combine with `--line`
  (new side) or `--old-line` (old/removed side) to target a specific line. Omit both flags for a file-level comment.

  Use `--reply` to reply to an existing discussion thread. The value can be a full discussion ID or a unique prefix of
  at least 8 characters. Find discussion IDs with `glab mr note list`.

  The flag rules are:

  - `--line` and `--old-line` require `--file`, and cannot be used together.
  - `--file` and `--reply` are mutually exclusive.

  `--attach` uploads a file and references it at the end of the comment. Repeat the flag for more than one file, or pass
  `-` to read the file from standard input. The upload happens immediately, even though the comment stays pending. An
  attachment is content on its own, so a comment with only `--attach` does not prompt for a body. When standard input is
  not a terminal, it is read as the comment body, unless `--attach -` reads the file from standard input. The command
  waits until standard input closes, so to post only the attachment from a script, redirect standard input from
  `/dev/null`.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr note draft create [<id> | <branch>] [--flags]

  EXAMPLES

    # Add a pending comment to merge request 123
    glab mr note draft create 123 -m "Consider renaming this."

    # Add a pending comment to the current branch's merge request
    glab mr note draft create -m "Looks good overall."

    # Pipe the body from stdin
    echo "Needs a test." | glab mr note draft create 123

    # Add a pending diff comment on line 42 of main.go
    glab mr note draft create 123 --file main.go --line 42 -m "Off-by-one?"

    # Add a pending diff comment on lines 10-15
    glab mr note draft create 123 --file main.go --line 10:15 -m "Extract this block."

    # Add a pending diff comment on a removed line
    glab mr note draft create 123 --file main.go --old-line 7 -m "Why was this removed?"

    # Add a pending reply to an existing discussion thread
    glab mr note draft create 123 --reply abc12345 -m "Agreed."

    # Keep the ID of the pending comment for a later update
    id=$(glab mr note draft create 123 -m "First pass")

  FLAGS

    --attach      (Experimental) Upload a file and reference it at the end of the comment. Use "-" to read the file from standard input. Repeat the flag to attach multiple files.
    --file        File path for a diff comment, like <path/to/file>. Targets the latest merge request diff version.
    -h --help     Show help for this command.
    --line        Line in the new version. A single line number, like 42, or a range, like 10:15.
    -m --message  Comment message. If omitted, opens an editor or reads from stdin.
    --old-line    Line in the old version, for commenting on a removed line.
    --reply       Reply to an existing discussion. Accepts a full discussion ID or a unique prefix of at least 8 characters.
    -R --repo     Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr note draft list

```text

  Human-readable output shows the ID of each pending comment, the file and line it targets, and the discussion it
  replies to. Pass the ID to `glab mr note draft update` or `glab mr note draft delete`.

  JSON output returns the pending comment objects as the API reports them.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr note draft list [<id> | <branch>] [--flags]

  EXAMPLES

    # List your pending review comments on the current branch's merge request
    glab mr note draft list

    # List your pending review comments on merge request 123
    glab mr note draft list 123

    # List only pending comments on a specific file
    glab mr note draft list 123 --file src/main.go

    # Print the IDs of your pending comments
    glab mr note draft list 123 -F json | jq '.[].id'

  FLAGS

    --file       Show only pending diff comments on this file path.
    -h --help    Show help for this command.
    --jq         Filter JSON output with a jq expression.
    -F --output  Format output as: text, json. (text)
    -R --repo    Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr note draft update

<!-- help-capture: 9b430a11f:d78681dd5bde -->

```text

  Replace the body of a pending review comment before you publish the review. `<draft-note-id>` is the ID printed by
  `glab mr note draft create` or listed by `glab mr note draft list`.

  You can change only the body. A pending diff comment stays on the same file and lines. Pending comments on images
  cannot be updated from the command line, because their position cannot be preserved.

  `--attach` uploads a file and references it at the end of the comment. Repeat the flag for more than one file, or pass
  `-` to read the file from standard input. Without `--message`, standard input that is not a terminal is read as the
  new body. It replaces the existing body, unless `--attach -` reads the file from standard input. With neither `--
  message` nor piped input, the references are added to the body the comment already has, instead of replacing it. The
  command waits until standard input closes, so to keep the existing body from a script, redirect standard input from
  `/dev/null`.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr note draft update <draft-note-id> [<id> | <branch>] [--flags]

  EXAMPLES

    # Update pending review comment 456 on merge request 123
    glab mr note draft update 123 456 -m "Revised comment"

    # Update a pending review comment on the current branch's merge request, composing in an editor
    glab mr note draft update 456

    # Pipe the new body from stdin
    echo "new body" | glab mr note draft update 123 456

    # Add a screenshot to the existing comment body
    glab mr note draft update 123 456 --attach ./screenshot.png

  FLAGS

    --attach      (Experimental) Upload a file and reference it at the end of the comment. Use "-" to read the file from standard input. Repeat the flag to attach multiple files.
    -h --help     Show help for this command.
    -m --message  New comment body. If omitted, opens an editor or reads from stdin.
    -R --repo     Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr note draft delete

```text

  Discard a pending review comment before you publish the review. `<draft-note-id>` is the ID printed by `glab mr note
  draft create` or listed by `glab mr note draft list`.

  Deletion is permanent and cannot be undone. Unless you pass `--yes`, the command shows the comment and prompts you to
  confirm. When not running interactively, `--yes` is required.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr note draft delete <draft-note-id> [<id> | <branch>] [--flags]

  EXAMPLES

    # Delete pending review comment 456 from merge request 123
    glab mr note draft delete 123 456

    # Delete a pending review comment on the current branch's merge request
    glab mr note draft delete 456

    # Delete without confirmation
    glab mr note draft delete 123 456 --yes

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    -y --yes   Skip confirmation prompt.

```

## mr note draft publish

```text

  Publish every pending review comment you created on a merge request, as when you submit a review from the merge
  request page. Only your own pending comments are published; other reviewers' pending comments are unaffected. Check
  what is pending with `glab mr note draft list` first.

  Use `--message` to add a summary note to the merge request when publishing, and `--internal` to restrict that summary
  to project members with at least the Reporter role.

  Use `--reviewer-state` to set your review state on the merge request. Neither state records a formal approval; use
  `glab mr approve` to approve. If you are the merge request author, GitLab ignores this flag unless you are also listed
  as one of the reviewers.

  Unless you pass `--yes`, the command shows the number of pending comments and prompts you to confirm. When not running
  interactively, `--yes` is required. If there are no pending comments, the command exits with an error.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr note draft publish [<id> | <branch>] [--flags]

  EXAMPLES

    # Publish your pending review comments on merge request 123
    glab mr note draft publish 123

    # Publish the current branch's pending review comments
    glab mr note draft publish

    # Publish with a summary note and request changes
    glab mr note draft publish 123 -m "A few blockers, see the comments." --reviewer-state requested_changes

    # Publish without confirmation
    glab mr note draft publish 123 --yes

  FLAGS

    -h --help         Show help for this command.
    --internal        Mark the summary note as internal. Requires --message.
    -m --message      Summary note to add to the merge request when publishing.
    -R --repo         Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --reviewer-state  Set the review state after publishing: requested_changes, reviewed. Does not record a formal approval.
    -y --yes          Skip confirmation prompt.

```

## mr note update

<!-- help-capture: 9b430a11f:4e31102547dd -->

```text

  Replace the body of an existing note on a merge request.

  `<note-id>` is a numeric note ID, not a hex discussion ID.
  You can find note IDs with:

  - `glab mr note list -F json` (the `.id` field)
  - Note URLs: `.../merge_requests/1#note_12345`

  You can change only the note body. You cannot move the position of diff notes.

  `--attach` uploads a file and references it at the end of the note. Repeat the flag for more than one file, or pass `-
  ` to read the file from standard input. Without `--message`, standard input that is not a terminal is read as the new
  body. It replaces the existing body, unless `--attach -` reads the file from standard input. With neither `--message`
  nor piped input, the references are added to the body the note already has, instead of replacing it. The command waits
  until standard input closes, so to keep the existing body from a script, redirect standard input from `/dev/null`.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr note update <note-id> [<id> | <branch>] [--flags]

  EXAMPLES

    # Update note 12345 on merge request 1 with a new message
    glab mr note update 1 12345 -m "Updated comment"

    # Update a note on the current branch's merge request, composing in an editor
    glab mr note update 12345

    # Pipe the new body from stdin
    echo "new body" | glab mr note update 1 12345

    # Add a screenshot to the existing note body
    glab mr note update 1 12345 --attach ./screenshot.png

  FLAGS

    --attach      (Experimental) Upload a file and reference it at the end of the note. Use "-" to read the file from standard input. Repeat the flag to attach multiple files.
    -h --help     Show help for this command.
    -m --message  New note body. If omitted, opens an editor or reads from stdin.
    -R --repo     Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr note list

```
Fetches and displays merge request discussions.
Human-readable output shows an eight-character prefix for each non-system
discussion. Use the characters before the ellipsis with
`glab mr note create --reply`. JSON output preserves the full discussion ID in
the `id` field of each discussion object. Extract it with:
`glab mr note list -F json | jq -r '.[].id'`.
Supports filtering by note type, resolution state, and file path.
Supports JSON output for scripting.

USAGE
  glab mr note list [<id> | <branch>] [flags]

EXAMPLES
  # List all discussions on the current branch's MR
  glab mr note list

  # List diff comments only
  glab mr note list --type diff

  # List unresolved discussions
  glab mr note list --state unresolved

  # List discussions on a specific file
  glab mr note list --file src/main.go

  # JSON output for scripting
  glab mr note list -F json | jq '.[].notes[].body'

  # List discussions on MR 123
  glab mr note list 123

FLAGS
      --file string    Show only diff notes on this file path.
  -F, --output string  Format output as: text, json. (default "text")
      --jq string      Filter JSON output with a jq expression.
      --state string   Resolution state: all, resolved, unresolved. (default "all")
  -t, --type string    Note type: all, general, diff, system. (default "all")

INHERITED FLAGS
  -h, --help           Show help for this command.
  -R, --repo string    Select another repository. OWNER/REPO, GROUP/NAMESPACE/REPO, full URL, and Git URL are accepted.
```

## mr note resolve

> Capture `d43ccacec` (key above).

```text

  Resolve a discussion on a merge request.

  The identifier can be one of the following:

  - Discussion ID: full 40-character hex string or an 8+ character prefix
  - Note ID: integer note ID (looks up the parent discussion automatically)

  The merge request comes first, then the discussion. Without a merge request, the merge request for the current branch
  is used. With --repo, the merge request is required.

  If a prefix matches multiple discussions, an error is returned with the ambiguous matches.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr note resolve <discussion-id> [<id> | <branch>] [--flags]

  EXAMPLES

    # Resolve a discussion on merge request 123 by prefix
    glab mr note resolve 123 abc12345

    # Resolve a discussion on merge request 123 in another repository
    glab mr note resolve 123 abc12345 -R OWNER/REPO

    # Resolve a discussion by note ID
    glab mr note resolve 3107030349

    # Resolve a discussion by prefix (8+ chars, auto-detects merge request from branch)
    glab mr note resolve abc12345

    # Resolve a discussion by full ID
    glab mr note resolve abc12345deadbeef1234567890abcdef12345678

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```


## mr note reopen

> Capture `d43ccacec` (key above).

```text

  Reopen a discussion on a merge request.

  The identifier can be one of the following:

  - Discussion ID: full 40-character hex string or an 8+ character prefix
  - Note ID: integer note ID (looks up the parent discussion automatically)

  The merge request comes first, then the discussion. Without a merge request, the merge request for the current branch
  is used. With --repo, the merge request is required.

  If a prefix matches multiple discussions, an error is returned with the ambiguous matches.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr note reopen <discussion-id> [<id> | <branch>] [--flags]

  EXAMPLES

    # Reopen a discussion on merge request 123 by prefix
    glab mr note reopen 123 abc12345

    # Reopen a discussion on merge request 123 in another repository
    glab mr note reopen 123 abc12345 -R OWNER/REPO

    # Reopen a discussion by note ID
    glab mr note reopen 3107030349

    # Reopen a discussion by prefix (8+ chars, auto-detects merge request from branch)
    glab mr note reopen abc12345

    # Reopen a discussion by full ID
    glab mr note reopen abc12345deadbeef1234567890abcdef12345678

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr rebase

<!-- help-capture: 685c1cbd7:ddd867631b56 -->

```text

  If you don't have permission to push to the merge request's source branch, you'll get a 403 Forbidden response.


  USAGE

    glab mr rebase [<id> | <branch>] [--flags]

  EXAMPLES

    # Rebase merge request 123
    glab mr rebase 123

    # Rebase current branch
    glab mr rebase

    # Rebase merge request from branch
    glab mr rebase branch
    glab mr rebase branch --skip-ci

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --skip-ci  Rebase merge request while skipping CI/CD pipeline.

```

## mr reopen

<!-- help-capture: 2e352a17e:e6db497b2fce -->

```text

  You can reopen multiple merge requests by passing multiple IDs
  or branch names.


  USAGE

    glab mr reopen [<id>... | <branch>...] [--flags]

  EXAMPLES

    # Reopen merge request 123
    glab mr reopen 123

    # Reopen merge requests 123, 456, and 789
    glab mr reopen 123 456 789

    # Reopen merge requests from branches branch-1 and branch-2
    glab mr reopen branch-1 branch-2

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr revoke

<!-- help-capture: 2e352a17e:7a188b2a1b92 -->

```text

  Defaults to the currently checked-out branch.


  USAGE

    glab mr revoke [<id> | <branch>] [--flags]

  EXAMPLES

    # Revoke approval on a merge request
    glab mr revoke 123
    glab mr unapprove 123
    glab mr revoke branch

    # Revoke approval on the currently checked out branch
    glab mr revoke
    # Revoke approval on merge request 123 on branch 456
    glab mr revoke 123 branch 456

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr subscribe

<!-- help-capture: 2e352a17e:5180a6c5710a -->

```text

  You receive notifications for updates when subscribed.


  USAGE

    glab mr subscribe [<id> | <branch>] [--flags]

  EXAMPLES

    # Subscribe to a merge request
    glab mr subscribe 123
    glab mr sub 123
    glab mr subscribe branch

    # Subscribe to multiple merge requests
    glab mr subscribe 123 branch

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr todo

```

  Add a to-do item to merge request.

  USAGE

    glab mr todo [<id> | <branch>] [--flags]

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

## mr unsubscribe

<!-- help-capture: 2e352a17e:67a07f75cbd1 -->

```text

  You no longer receive notifications after unsubscribing.


  USAGE

    glab mr unsubscribe [<id> | <branch>] [--flags]

  EXAMPLES

    # Unsubscribe from a merge request
    glab mr unsubscribe 123
    glab mr unsub 123
    glab mr unsubscribe branch

    # Unsubscribe from multiple merge requests
    glab mr unsubscribe 123 branch

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## mr update

> Capture `d43ccacec` (key above).

```text

  Defaults to the currently checked-out branch. Use `--fill` to
  automatically fill the title and description from the commit history.

  `--attach` uploads a file and references it at the end of the description. Repeat the flag for more than one file, or
  pass `-` to read the file from standard input. Without `--description` the references are added to the description the
  merge request already has, instead of replacing it.

  The `--attach` flag is an experiment. It might be
  unstable or removed at any time, and is not ready for production use.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab mr update [<id> | <branch>] [--flags]

  EXAMPLES

    # Mark a merge request as ready
    glab mr update 23 --ready

    # Mark a merge request as draft
    glab mr update 23 --draft

    # Updates the merge request for the current branch
    glab mr update --draft

    # Select the open merge request when a branch also has merged requests
    glab mr update feature-branch --state opened --ready

    # Update merge request with commit information
    glab mr update 23 --fill --fill-commit-body --yes

    # Read the description from a file
    glab mr update 23 --description-file description.md

    # Read the description from standard input
    cat description.md | glab mr update 23 --description-file -

    # Add a screenshot to the existing description
    glab mr update 23 --attach ./screenshot.png

  FLAGS

    -a --assignee           Assign users via username. Prefix with '!' or '-' to remove from existing assignees, '+' to add. Otherwise, replace existing assignees with given users. Multiple usernames can be comma-separated or specified by repeating the flag.
    --attach                (Experimental) Upload a file and reference it at the end of the description. Use "-" to read the file from standard input. Repeat the flag to attach multiple files.
    -d --description        Merge request description. Set to "-" to open an editor.
    --description-file      Read the merge request description from a file. Use "-" to read from standard input.
    --draft                 Mark merge request as a draft.
    -f --fill               Do not prompt for title or body, and just use commit info.
    --fill-commit-body      Fill body with each commit body when multiple commits. Can only be used with --fill.
    -h --help               Show help for this command.
    -l --label              Add labels.
    --lock-discussion       Lock discussion on merge request.
    -m --milestone          Title of the milestone to assign. Set to "" or 0 to unassign.
    -r --ready              Mark merge request as ready to be reviewed and merged.
    --remove-source-branch  Toggles the removal of the source branch on merge.
    -R --repo               Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --reviewer              Request review from users by their usernames. Prefix with '!' or '-' to remove from existing reviewers, '+' to add. Otherwise, replace existing reviewers with given users. Multiple usernames can be comma-separated or specified by repeating the flag.
    --squash-before-merge   Toggles the option to squash commits into a single commit when merging.
    --state                 Filter by state when selecting a merge request by branch: opened, closed, merged, locked, any. Ignored for IDs and URLs. (any)
    --target-branch         Set target branch.
    -t --title              Title of merge request.
    --unassign              Unassign all users.
    -u --unlabel            Remove labels.
    --unlock-discussion     Unlock discussion on merge request.
    --wip                   Mark merge request as a work in progress. Alternative to --draft.
    -y --yes                Skip confirmation prompt.

```

## mr view

<!-- help-capture: 2e352a17e:45a8acbcae9f -->

```text

  You can use a branch name or ID. Use `--web` to open in a browser.


  USAGE

    glab mr view [<id | branch>] [--flags]

  EXAMPLES

    glab mr view 123
    glab mr view branch-name
    glab mr view 123 --comments
    glab mr view 123 --web

  FLAGS

    -c --comments     Show merge request comments and activities.
    -h --help         Show help for this command.
    --jq              Filter JSON output with a jq expression.
    -F --output       Format output as: text, json. (text)
    -p --page         Page number.
    -P --per-page     Number of items to list per page. (20)
    -R --repo         Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --resolved        Show only resolved discussions (implies --comments).
    -s --system-logs  Show system activities and logs.
    --unresolved      Show only unresolved discussions (implies --comments).
    -w --web          Open merge request in a browser. Uses default browser or browser specified in BROWSER variable.

```
