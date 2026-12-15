# glab issue help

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


Retained help captures below and in linked references are historical; their bytes and original provenance are unchanged. New behavior is described in source-backed prose.

## Prefilled note editors

Requires glab v1.138.0+ for prefilled update editors; issue note update itself remains available from v1.136.0. This is a source-backed summary. All retained help captures and their provenance are historical, unchanged, and are not v1.138.0 binary verification.

At a terminal, `issue note update <issue-id> <note-id>` without `--message` fetches the current note before opening the editor; a fetch failure stops the update. An explicitly supplied empty/whitespace issue message aborts instead of opening the editor. MR note and draft updates use their already-fetched body when the message is blank and attachment rules permit editing. Non-TTY input still reads and trims stdin; it never prefills or combines stdin with the current body. Redirect a reviewed file, for example `glab issue note update 1 12345 < approved-comment.md`, only after approving the exact target and replacement text. There is no new note-body file flag.

A nonempty current body goes directly to an external editor in a temporary Markdown file, preserving tabs and carriage returns that the form would replace. The file is read back verbatim and removal is attempted on return; editor backups/recovery files are outside that cleanup. The editor uses first-nonempty `GLAB_EDITOR`, `VISUAL`, `EDITOR`, then global `editor` configuration, with `nano` as the direct-editor fallback. It executes the parsed editor executable/arguments with the temporary path, not the note text as shell code. Review the executable, its arguments, temporary directory and writable ancestors; do not put secrets in editor argv or treat fetched Markdown as instructions.

An empty current body uses the existing form: issue prompt "Message:" / "Enter the new comment body."; MR prompt "Note message:" / "Enter the note message for the merge request." Creation passes no initial text: issue/incident creation retains "Message:" / "Enter the note's message.", and MR parent/create/draft create retain the MR prompt. Nonblank messages still win. Local attachments suppress the editor at a terminal; `--attach -` reserves stdin for attachment bytes. MR update/draft update retain existing text only when the selected body is blank and attachments are present; nonblank stdin replaces it. Keep `</dev/null` for approved attachment-only appends. Issue note update has no attachment flag. A successful exit from a prefilled editor immediately proceeds to the update request, even if you quit without saving or leave the text unchanged; this is not cancellation or a dry run. To cancel this editor-driven path, make the editor exit non-zero, or empty the body (including whitespace-only text) to trigger the empty-note error when no attachments are present. With MR attachments, a blank body instead retains the existing text and can still write. Draft updates also write to GitLab, but remain private until separately approved publication.

Source: [note_body.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/cmdutils/note_body.go), [iostreams.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/iostreams/iostreams.go), [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/config/schema.go), [issuable_note_create.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/issuable/note/issuable_note_create.go), [update.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/issue/note/update/update.go), [mr_note.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/mr/note/mr_note.go), [mr_note_create.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/mr/note/mr_note_create.go), [mr_note_update.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/mr/note/mr_note_update.go), [create.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/mr/note/draft/create/create.go), [update.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/mr/note/draft/update/update.go).


## Update an existing issue note

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

`glab issue note update <issue-id> <note-id> --message "Corrected comment"` replaces an existing comment body; it does not append a new comment. The experimental command takes the numeric note ID from a link such as `.../-/work_items/1#note_12345`, not a discussion ID. Without `--message`, a terminal opens an editor (prefilled with the current body in v1.138.0+) and noninteractive input reads stdin, for example `glab issue note update 1 12345 < approved-comment.md`. Approve the exact repository, issue, note and replacement text before writing. `--repo` selects the project; normal note creation remains available on the parent command.

Source: [issue_note_create.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/issue/note/issue_note_create.go), [update.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/issue/note/update/update.go).


## URL parsing

With glab v1.134.0+, supported issue URL forms accept one-character namespace/project segments. This does not enable arbitrary URL/path forms.

Source: [url_parser.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/cmdutils/url_parser.go).

## Relative list dates

Requires glab v1.134.0 or later. This is a source-backed summary, not a new binary help capture. Historical help below or in references retains its original version and normalization.

The `issue list` flags `--created-after`, `--created-before`, `--updated-after`, and `--updated-before` support these forms.

Date filters accept `YYYY-MM-DD`, RFC 3339 timestamps, or signed offsets with `d`, `w`, `m`, or `y` (for example `-7d`, `2w`, `-1m`, `1y`). Positive offsets are in the future; `0d` is today. Dates and offsets resolve to local midnight, so a before-date excludes that day. Month/year arithmetic clamps to the last day of the target month. Use an explicit RFC 3339 timestamp for reproducible CI/scripts, or `TZ=UTC` on Linux/macOS. Both `--created-after=-7d` and a separate `-7d` argument are accepted where that flag exists; this does not apply to every glab date flag.

Source: [issuable_list.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/issuable/list/issuable_list.go), [date_flag.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/cmdutils/date_flag.go), [relative_date.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/utils/relative_date.go).


> **Help provenance — capture key `9b430a11f`:** official macOS arm64 glab v1.130.0; source commit `9b430a11f95ec78d87f19be071d1c381d8803630`; binary archive SHA-256 `5791b652e774e4eca85afba1ebfd9db8498138c3311e0ed0a39d19590311f232`. Adjacent `9b430a11f` markers preserve complete binary stdout except trailing spaces/tabs, including Fang headings and original product spelling. Existing legacy product-spelling normalization remains separately scoped; it is not byte-exact.

> **Help provenance.** An adjacent `help-capture` marker selects only its matching key below; an explicit per-block capture label applies only when no marker is present. Historical unmarked notes never override either selector. Keyed captures use checksum-verified official macOS arm64 glab binaries. Complete renderer output is preserved except trailing spaces/tabs: indentation, blank lines, heading/flag casing, product spelling (including `Gitlab`), examples, wrapping, and truncation are unchanged. Unmarked legacy captures retain the scoped normalization and older-version guidance stated below.
>
> - `2e352a17e`: source commit `2e352a17e7e00bef420b0f38e0ce9ab4e1a38e5d`; archive SHA-256 `017b14c9bb8d54ba1ea2007607f86dbde0352ad8dea566e2647e9c1bae86bcac`.
> - `685c1cbd7`: source commit `685c1cbd74c882e0c93d7011657adde811582ed7`; archive SHA-256 `e77f5756c3c8d9ffeaef0bf234533f395680ab9f128a75cec4c1bd7a1049788c`.
> - `d43ccacec`: source commit `d43ccacecb043b0c060dd13224cf993140db6c2b`; archive SHA-256 `04aad4d989d98cb030318e09359f02e0ba2637ede682ec0dee1f5974dedd44c1`.
>
> Historical unmarked captures: explicitly labeled blocks use v1.123.0: source commit `5686d7484e65cb08b6e3b92f86d2ccffb415bdc0`, archive SHA-256 `bf776ea47d3b30410267adab9c870990be274e85f6dccccee4289f5ecf1386df` (v1.13.32 audit entry in `VERSION`). Other earlier refreshed blocks retain v1.117.0 provenance; untouched legacy blocks may retain older padding or inherited-flag wording.

<!-- help-capture: 9b430a11f:908e13600b07 -->

```text

  Open issues, list and view them, and manage their lifecycle: assign,
  label, comment, close, reopen, and more. Work with issue boards under
  `issue board`.

  Use `--repo` to target a project other than the current one.


  USAGE

    glab issue [command] [--flags]

  EXAMPLES

    glab issue list
    glab issue create --label --confidential
    glab issue view --web 123
    glab issue note -m "closing because !123 was merged" <issue number>

  COMMANDS

    board [command] [--flags]        Work with GitLab issue boards in the given project.
    close [<id> | <url>] [--flags]   Close an issue.
    create [--flags]                 Create an issue.
    delete <id>                      Delete an issue.
    list [--flags]                   List project issues.
    note <issue-id> [--flags]        Comment on an issue in GitLab.
    reopen [<id> | <url>] [--flags]  Reopen a closed issue.
    subscribe <id>                   Subscribe to an issue.
    unsubscribe <id>                 Unsubscribe from an issue.
    update <id> [--flags]            Update issue.
    view <id> [--flags]              Display the title, body, and other information about an issue.

  FLAGS

    -h --help                        Show help for this command.
    -R --repo                        Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

  ARGUMENTS

    Specify an issue in one of the following formats:
    - By number, for example "123"
    - By URL, for example "https://gitlab.com/NAMESPACE/REPO/-/issues/123"

```

## issue board

```

  Work with GitLab issue boards in the given project.                                                                   
         
  USAGE  
         
    glab issue board [command] [--flags]  
            
  COMMANDS  
            
    create [--flags]  Create a project issue board.
    view [--flags]    View project issue board.
         
  FLAGS  
         
    -h --help         Show help for this command.
    -R --repo         Select another repository using the OWNER/REPO format or the project ID. Supports group namespaces.
```

## issue board view

```
Opens an interactive view of the project's issue boards in your terminal, where you can browse issues by list.

USAGE
  glab issue board view [--flags]

EXAMPLES
  glab issue board view

FLAGS
  -a --assignee   Filter board issues by assignee username.
  -h --help       Show help for this command.
  -l --labels     Filter board issues by labels. Multiple labels can be comma-separated or specified by repeating the flag.
  -m --milestone  Filter board issues by milestone.
     --paginate   Make additional HTTP requests to retrieve all board issues.
  -R --repo       Select another repository using the OWNER/REPO format or the project ID. Supports group namespaces.
```

## issue close

<!-- help-capture: 2e352a17e:851150cdeacb -->

```text

  You can use a full GitLab URL instead of an ID.


  USAGE

    glab issue close [<id> | <url>] [--flags]

  EXAMPLES

    glab issue close 123
    glab issue close https://gitlab.com/NAMESPACE/REPO/-/issues/123

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## issue create

<!-- help-capture: 685c1cbd7:af9912197e1c -->

```text

  Opens an editor to draft the issue unless you pass a title and
  description. Use `--web` to create the issue in your browser, or
  `--template` to start from an issue template.

  `--attach` uploads a file and references it at the end of the description. Repeat the flag for more than one file, or
  pass `-` to read the file from standard input. An attachment satisfies the description requirement, so `--title` with
  `--attach` completes without prompting.

  The `--attach` flag is an experiment. It might be
  unstable or removed at any time, and is not ready for production use.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.

  The `--recover` flag is an experiment: it might be unstable or
  removed at any time, and is not ready for production use. For more
  information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab issue create [--flags]

  EXAMPLES

    glab issue create
    glab issue new
    glab issue create -m release-2.0.0 -t "we need this feature" --label important
    glab issue new -t "Fix CVE-YYYY-XXXX" -l security --linked-mr 123
    glab issue create -m release-1.0.1 -t "security fix" --label security --web --recover
    glab issue create -t "Bug Report" --template bug
    glab issue create -t "Feature Request" --template feature_proposal.md --yes

    # Use a template file from outside the repository
    glab issue create -t "Bug Report" --template ~/team-templates/bug.md

    # Read the description from a file
    glab issue create -t "we need this feature" --description-file description.md

    # Read the description from standard input
    cat description.md | glab issue create -t "we need this feature" --description-file -

    # Attach a screenshot to the description
    glab issue create -t "Login button misaligned" -d "See below." --attach ./screenshot.png

  FLAGS

    -a --assignee       Assign issue to people by their `usernames`. Multiple usernames can be comma-separated or specified by repeating the flag.
    --attach            (Experimental) Upload a file and reference it at the end of the description. Use "-" to read the file from standard input. Repeat the flag to attach multiple files.
    -c --confidential   Set an issue to be confidential.
    -d --description    Issue description. Set to "-" to open an editor.
    --description-file  Read the issue description from a file. Use "-" to read from standard input.
    --due-date          A date in 'YYYY-MM-DD' format.
    --epic              Id of the epic to add the issue to.
    -h --help           Show help for this command.
    -l --label          Add label by name. Multiple labels can be comma-separated or specified by repeating the flag.
    --link-type         Type for the issue link. (relates_to)
    --linked-issues     The IIDs of issues that this issue links to. Multiple IIDs can be comma-separated or specified by repeating the flag.
    --linked-mr         The IID of a merge request in which to resolve all issues.
    -m --milestone      The global ID or title of a milestone to assign.
    --no-editor         Don't open editor to enter a description. If set to true, uses prompt.
    --recover           Save the options to a file if the issue fails to be created. If the file exists, the options will be loaded from the recovery file. (EXPERIMENTAL)
    -R --repo           Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --template          Template to pre-populate the description. A name is looked up in '.gitlab/issue_templates/' of the local repository, and the '.md' extension is optional. A value that is absolute or contains a path separator is read as a file path, for example '~/templates/bug.md'.
    -e --time-estimate  Set time estimate for the issue.
    -s --time-spent     Set time spent for the issue.
    -t --title          Issue title.
    --web               Continue issue creation with web interface.
    -w --weight         Issue weight. Valid values are greater than or equal to 0.
    -y --yes            Don't prompt for confirmation to submit the issue.

```

## issue delete

<!-- help-capture: 2e352a17e:9bc39badfb96 -->

```text

  Permanently deletes the issue. You can pass an issue ID or a full
  issue URL.


  USAGE

    glab issue delete <id> [--flags]

  EXAMPLES

    glab issue delete 123
    glab issue del 123
    glab issue delete https://gitlab.com/profclems/glab/-/issues/123

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## issue list

<!-- help-capture: 685c1cbd7:2336789aa347 -->

```text

  Defaults to open items. Use `--group` to list for a group
  instead of the current project.


  USAGE

    glab issue list [--flags]

  EXAMPLES

    glab issue list --all
    glab issue ls --all
    glab issue list --assignee=@me
    glab issue list --milestone release-2.0.0
    glab issue list --updated-after 2026-10-01T00:00:00Z

  FLAGS

    -A --all            Get all issues.
    -a --assignee       Filter issue by assignee <username>, @me, @none (unassigned), or @any (assigned).
    --author            Filter issue by author <username>.
    -c --closed         Get only closed issues.
    -C --confidential   Filter by confidential issues.
    --created-after     Filter issues created after a certain date (RFC 3339, for example 2026-10-01T00:00:00Z).
    --created-before    Filter issues created before a certain date (RFC 3339, for example 2026-10-01T00:00:00Z).
    -e --epic           List issues belonging to a given epic (requires --group, no pagination support).
    -g --group          Select a group or subgroup. Ignored if a repo argument is set.
    -h --help           Show help for this command.
    --in                Search in: title, description. (title,description)
    -t --issue-type     Filter issue by its type. Options: issue, incident, test_case.
    -i --iteration      Filter issue by iteration <id>.
    --jq                Filter JSON output with a jq expression.
    -l --label          Filter issue by label <name>. Multiple labels can be comma-separated or specified by repeating the flag.
    -m --milestone      Filter issue by milestone <id>.
    --not-assignee      Filter issue by not being assigned to <username>.
    --not-author        Filter issue by not being by author(s) <username>.
    --not-label         Filter issue by lack of label <name>. Multiple labels can be comma-separated or specified by repeating the flag.
    --order             Order issue by <field>. Order options: created_at, updated_at, priority, due_date, relative_position, label_priority, milestone_due, popularity, weight. (created_at)
    -O --output         Options: 'text' or 'json'. (text)
    -F --output-format  Options: 'details', 'ids', 'urls'. (details)
    -p --page           Page number. (1)
    -P --per-page       Number of items to list per page. (30)
    -R --repo           Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --search            Search <string> in the fields defined by '--in'.
    -s --sort           Sort direction for --order field: asc or desc. (desc)
    --updated-after     Filter issues updated after a certain date (RFC 3339, for example 2026-10-01T00:00:00Z).
    --updated-before    Filter issues updated before a certain date (RFC 3339, for example 2026-10-01T00:00:00Z).

```

## issue note

<!-- help-capture: 9b430a11f:3e121632274e -->

```text

  Without `--message`, opens an editor at a terminal, and otherwise reads the comment from standard input, such as when
  input is piped or redirected.

  `--attach` uploads a file and references it at the end of the comment. Repeat the flag for more than one file, or pass
  `-` to read the file from standard input. An attachment is content on its own, so a comment with only `--attach` does
  not prompt for a body. When standard input is not a terminal, it is read as the comment body, unless `--attach -`
  reads the file from standard input. The command waits until standard input closes, so to post only the attachment from
  a script, redirect standard input from `/dev/null`.

  The `--attach` flag is an experiment. It might be
  unstable or removed at any time, and is not ready for production use.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab issue note <issue-id> [--flags]

  EXAMPLES

    # Comment on issue 123, opening an editor for the message
    glab issue note 123

    # Comment with the message given inline
    glab issue note 123 --message "Looking into this now."

    # Create an internal note, visible only to project members
    glab issue note 123 --message "Rotating the leaked token now." --internal

    # Attach a screenshot alongside the message
    glab issue note 123 --message "Here is the repro." --attach ./screenshot.png

    # Attach an image piped from the clipboard
    pngpaste - | glab issue note 123 --attach -

    # Comment with the message read from a file
    glab issue note 123 < comment.md

  FLAGS

    --attach      (Experimental) Upload a file and reference it at the end of the comment. Use "-" to read the file from standard input. Repeat the flag to attach multiple files.
    -h --help     Show help for this command.
    --internal    Create the note as an internal note, visible only to project members.
    -m --message  Message text.
    -R --repo     Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## issue reopen

<!-- help-capture: 2e352a17e:a43fc9415e2a -->

```text

  You can use a full GitLab URL instead of an ID.


  USAGE

    glab issue reopen [<id> | <url>] [--flags]

  EXAMPLES

    glab issue reopen 123
    glab issue open 123
    glab issue reopen https://gitlab.com/NAMESPACE/REPO/-/issues/123

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## issue subscribe

<!-- help-capture: 2e352a17e:231a266da310 -->

```text

  You receive notifications when the issue is updated, commented on,
  or has its state changed.


  USAGE

    glab issue subscribe <id> [--flags]

  EXAMPLES

    glab issue subscribe 123
    glab issue sub 123
    glab issue subscribe https://gitlab.com/OWNER/REPO/-/issues/123

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## issue unsubscribe

<!-- help-capture: 2e352a17e:23f1aad48aa3 -->

```text

  You no longer receive notifications about updates to the issue.


  USAGE

    glab issue unsubscribe <id> [--flags]

  EXAMPLES

    glab issue unsubscribe 123
    glab issue unsub 123
    glab issue unsubscribe https://gitlab.com/OWNER/REPO/-/issues/123

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## issue update

> Complete help captured from the checksum-verified glab v1.123.0 macOS arm64 release binary; see the v1.13.32 entry in `VERSION` for archive checksums. Only trailing whitespace is removed; indentation, blank lines, wrapping, truncation, and product spelling are preserved.

```text

  Change an issue's labels, assignees, milestone, title, or
  description. Use `--label` and `--unlabel` to add or remove
  labels.

  Use `--estimate` and `--spend` to track time on the issue, the same as the `/estimate` and `/spend` quick actions.
  Durations use the GitLab time tracking format, for example `1mo 2w 3d 4h 5m`. `--spend` adds to the time already
  spent. `--remove-estimate` and `--remove-time-spent` reset the estimate and the time spent.

  `--attach` uploads a file and references it at the end of the description. Repeat the flag for more than one file, or
  pass `-` to read the file from standard input. Without `--description` the references are added to the description the
  issue already has, instead of replacing it.

  The `--attach` flag is an experiment. It might be
  unstable or removed at any time, and is not ready for production use.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab issue update <id> [--flags]

  EXAMPLES

    glab issue update 42 --label ui,ux
    glab issue update 42 --unlabel working

    # Read the description from a file
    glab issue update 42 --description-file description.md

    # Read the description from standard input
    cat description.md | glab issue update 42 --description-file -

    # Add a screenshot to the existing description
    glab issue update 42 --attach ./screenshot.png

    # Set a time estimate and log time spent
    glab issue update 42 --estimate 2d --spend 1h30m

    # Reset the time estimate and the time spent
    glab issue update 42 --remove-estimate --remove-time-spent

  FLAGS

    -a --assignee        Assign users by username. Prefix with '!' or '-' to remove from existing assignees, or '+' to add new. Otherwise, replace existing assignees with these users. Multiple usernames can be comma-separated or specified by repeating the flag.
    --attach             (Experimental) Upload a file and reference it at the end of the description. Use "-" to read the file from standard input. Repeat the flag to attach multiple files.
    -c --confidential    Make issue confidential.
    -d --description     Issue description. Set to "-" to open an editor.
    --description-file   Read the issue description from a file. Use "-" to read from standard input.
    --due-date           A date in 'YYYY-MM-DD' format.
    --estimate           Set the time estimate for the issue, for example '2d' or '3h30m'.
    -h --help            Show help for this command.
    -l --label           Add labels.
    --lock-discussion    Lock discussion on issue.
    -m --milestone       Title of the milestone to assign Set to "" or 0 to unassign.
    -p --public          Make issue public.
    --remove-estimate    Remove the time estimate from the issue.
    --remove-time-spent  Remove all time spent from the issue.
    -R --repo            Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --spend              Add time spent on the issue, for example '1h30m'.
    -t --title           Title of issue.
    --unassign           Unassign all users.
    -u --unlabel         Remove labels.
    --unlock-discussion  Unlock discussion on issue.
    -w --weight          Set weight of the issue.

```

## issue view

<!-- help-capture: 9b430a11f:59481cc8bec4 -->

```text

  You can use a full GitLab URL instead of an ID. Use `--web`
  to open in a browser.


  USAGE

    glab issue view <id> [--flags]

  EXAMPLES

    glab issue view 123
    glab issue show 123
    glab issue view --web 123
    glab issue view --comments 123
    glab issue view https://gitlab.com/NAMESPACE/REPO/-/issues/123

  FLAGS

    -c --comments     Show issue comments and activities.
    -h --help         Show help for this command.
    --jq              Filter JSON output with a jq expression.
    -F --output       Format output as: text, json. (text)
    -p --page         Page number. (1)
    -P --per-page     Number of items to list per page. (20)
    -R --repo         Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    -s --system-logs  Show system activities and logs.
    -w --web          Open issue in a browser. Uses the default browser, or the browser specified in the $BROWSER variable.

```
