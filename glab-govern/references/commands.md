# glab minder command reference (legacy glab govern)

## Off-window activity, effective jobs and policy groundwork

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

When the governance endpoint returns its specific 404 mentioning AI agent governance, sync treats AI Governance/external capture as off and advances past that activity rather than retaining it for later upload. Other 404s still fail/retry; they do not prove governance is off. The cursor is shared across project parts: another project's retry can retain those entries, allowing upload if governance is enabled meanwhile. Do not promise complete exclusion of all off-window activity or retroactively expand consent.

Folder attribution now uses glab's repository resolution: configured default remote, then upstream before origin, on authenticated GitLab hosts (including configured SSH aliases). Discovered Codex/Cursor sessions prefer their folder's current remotes; if the folder is gone or has no project, discovery can fall back to the remote recorded by the agent. Hook-recorded mappings and same-host/top-level-group boundaries remain. Review actual destinations, especially forks, before enabling discovery.

Fallback-job inspection follows launchd plist values and systemd ordering/reset/quoting rules, rather than treating raw file text as effective settings. Linux can ask `systemctl --user show` for the loaded service's Claude config environment; file fallback reads glab's unit and its own sorted drop-ins, rejects competing/shared overrides and unsupported `EnvironmentFile`, `UnsetEnvironment` or `PassEnvironment`, and does not model user-manager environment or unit aliases. Uncertainty is an error, not permission to overwrite shared settings. Setup propagates `CLAUDE_CONFIG_DIR` to the job. Replacement prevalidates values and stages files, but partial replacement/load/unload failures can leave changed files or the previous job running. Human-only setup/uninstall and upload approval remain required.

Policy snapshot fetching/saving and command/file normalization are internal groundwork in this tag: no command/hook calls the snapshot fetcher or matcher to enforce policy. Do not invent a snapshot CLI, claim setup installs a policy hook, or treat these changes as permission to alter security gates. The fetcher reads `projects/:path/security/policy_store/ai_tool_call_snapshot`, caps successful bodies at 4 MiB and validates schema, project and an explicit policies list. A 404 is ambiguous; failed fetches must retain a saved snapshot. Only an explicit empty policies list represents no policies. The writer uses owner-only atomic files under `tool-call-snapshots/<host>/<project>.json`; it does not make arbitrary writable/symlinked ancestors trustworthy.

The standalone normalization helpers preserve the original string and derive simple shell commands through supported prefixes, separators, substitutions and bounded nested scripts; file forms include cwd/home expansion, symlink/deepest-existing-parent resolution and macOS/Windows case variants. They do not execute shell text. Their existence is not active hook enforcement, universal shell parsing or a security boundary. Consent for actual audit uploads still covers prompts and tool arguments (including commands, paths and edits), outcomes/errors/duration, model/token usage, event IDs/timestamps and session identity/goal/version metadata. The event envelope also sends `session_id`; completion PATCH sends `status` and an available transcript `jsonl_sha256`. This checksum is additional uploaded metadata, not the transcript body. Redaction is best effort; response text and tool-output bodies are excluded, but errors and arguments can still contain sensitive content.

Source: [sync.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/audit/sync/sync.go), [parts.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/audit/sync/parts.go), [project.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/gaig/project.go), [fallbacksync.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/fallbacksync/fallbacksync.go), [systemd.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/fallbacksync/systemd.go), [setup.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/setup/setup.go), [fetch.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/policysnapshot/fetch.go), [policysnapshot.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/policysnapshot/policysnapshot.go), [command.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/toolcallmatcher/command.go), [filepath.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/toolcallmatcher/filepath.go), [events.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/audit/sync/events.go).


Historical complete help: [v1.135.0 captures](help-97b6c4d83.md). Older help fences below are historical; their bytes and normalization are retained.

## Setup offers and resumed sessions

Requires glab v1.135.0+. After eligible commands on macOS/Linux outside CI, glab can offer setup when an agent installation is detected, no governance recording is already configured, and a cached check says the repository's project is governed. A missing/stale result starts a detached read-only GitLab check for a later invocation; it writes `minder-prompt.json` in the glab config directory. Governance results cache for 24 hours, unanswered checks for one hour. The check reads `ai_governance_enabled`, available from GitLab 19.7 to users allowed to see that setting; an absent field or 403/404 suppresses the offer, so no offer does not prove governance is off. These checks are not transcript uploads. Help, governance commands, agent hooks and machine-invoked helpers are excluded; ordinary non-agent piped/noninteractive commands do not prompt. This feature does not change the completed command's exit status or stdout.

A human gets Yes / Not now / Never on stderr. Yes launches setup for detected agents and still requires setup's separate consent; Not now or interruption snoozes seven days. Never persists global `no_minder_prompt=true`; `GLAB_NO_MINDER_PROMPT=true` also suppresses offers. `minder_prompt_snoozed_at` is global RFC3339 state; uninstall snoozes another seven days. Invalid opt-out boolean values suppress the offer, while invalid/future snooze timestamps do not establish a valid snooze. Detected coding agents only get a rate-limited request to ask the user to run setup in their own terminal. An offer or governance-enabled response is not permission to install hooks/jobs or upload sessions. Codex detection uses `~/.codex`, not `CODEX_HOME`; Claude detection honors an absolute `CLAUDE_CONFIG_DIR`.

`audit sync --all` reopens completed Claude Code, Codex and Cursor sessions when transcript activity is newer than completion, unless the agent is paused. OpenCode's plugin records each resumed turn and clears completion instead. New eligible events sync again under the existing scope, then 24-hour inactivity completes the session again. A reopened session with no new events is completed locally without recreating an empty remote session. Completion does not mean a transcript can never upload again; retain setup-time/history limits and approval for continued recording.

Consent must cover prompt `content`/length/truncation, tool names/namespaces, call IDs and arguments (commands, file paths and edits), outcomes/errors/duration, response model and input/output/cache token counts, event IDs/timestamps, and agent identity. Session creation includes agent type/optional identity ID, sync type, goal, idempotency/parent IDs, supported version metadata and an eligible start time. Response text and tool-output bodies are not sent. Agent-specific omissions below remain; redaction is best effort and is not an assurance that prompts, arguments or errors contain no secrets.

Source: [setupprompt.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/govern/setupprompt/setupprompt.go), [check.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/govern/setupprompt/check/check.go), [cache.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/govern/internal/setupoffer/cache.go), [sync.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/govern/audit/sync/sync.go), [events.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/govern/audit/sync/events.go), [transcript.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/govern/audit/sync/transcript.go).


## Project sessions, configuration and human setup

Requires glab v1.134.0 or later. This is a source-backed summary, not a new binary help capture. Historical help below or in references retains its original version and normalization.

`minder setup` and `minder setup --uninstall` refuse execution when glab detects a coding agent, even with `--yes`. Have the user perform an explicitly approved setup/removal in their own terminal. Do not remove detection variables, change agent identity or use a wrapper to evade the refusal. Detection is environment-based and is not proof that an undetected invocation is human. Setup still does not authorize trust/approval-state changes or transcript uploads beyond the agreed scope.

`CLAUDE_CONFIG_DIR`, when set, selects Claude Code's settings and transcript directory instead of `~/.claude`; it must be absolute for hook setup. Doctor uses that location too. Relative paths are rejected for hook handling; uninstall may remove other components while reporting unreadable hooks, so verify completion. Existing hooks/jobs need an explicitly approved configuration update; changing an environment variable alone does not migrate records or prove a background service sees the same directory.

A session working in multiple GitLab projects now becomes a separate GitLab session per eligible project. Claude Code supplies folders per entry; Codex supplies them per turn and shell call; OpenCode and Cursor supply one folder per session. Attribution follows the recorded shell folder, not every target in a shell command, `git -C`, absolute path or API request. A hook-recorded folder and its same-repository descendants use that mapping; other folders use `origin` before v1.136.0, and glab's authenticated default/upstream/origin resolution with v1.136.0+. Entries with no folder use the last hook folder or `--repo` fallback.

Only projects on the original session host and in its original top-level group are eligible; that original boundary does not move when hooks later run elsewhere. Activity outside those projects, or in folders without a GitLab project, is not uploaded later. For non-governance refusals, if one project accepts the session and another does not, the rejected project's activity is not later replayed; if none accepts it, sync retries. With v1.136.0+, the specific governance-off response instead drops activity subject to the shared-cursor exception above. Approval must cover every eligible project and the actual prompts, arguments, response metadata (model and token usage), and other uploaded metadata; response text is not uploaded. `--repo` is not a promise to keep an entire multi-project session in one project.

Subsequent sync reuses each project's recorded GitLab project/session IDs instead of recreating the session on every turn. Before v1.136.0, a 404 on a reused session could trigger creation/lookup under its recorded key to distinguish a removed session from disabled governance. With v1.136.0+, a governance-endpoint 404 whose message contains `AI agent governance` is classified as governance/external capture being off without recreating the reused session. Other 404s while posting to or completing a reused session can trigger creation/lookup under its recorded key; another unclassified governance-endpoint 404 on that path remains a retried failure, not proof that governance is off. The shared-cursor exception above still applies. Local records therefore matter for continuity; do not delete them to force a replay. Doctor checks the glab paths used by Claude hooks, the OpenCode plugin and fallback job for missing binaries, missing `minder` command and build drift. A bare `glab` in a hook uses the agent's PATH, which can differ from the interactive shell. Diagnose privately and let the user approve repair; do not automatically install/update or rerun setup.

The release also adds schema-v2 policy-snapshot parsing and local tool-call matching primitives (shell, file and MCP patterns, block/ask-user actions). They have no operational hook/command caller in this tag. They do not establish active enforcement, snapshot freshness, support for skipped custom Rego rules, or a new command to configure policy.

Source: [setup.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/govern/setup/setup.go), [claudehooks.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/govern/internal/claudehooks/claudehooks.go), [sync.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/govern/audit/sync/sync.go), [parts.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/govern/audit/sync/parts.go), [hookprograms.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/govern/doctor/hookprograms.go), [policysnapshot.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/govern/internal/policysnapshot/policysnapshot.go), [toolcallmatcher.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/govern/internal/toolcallmatcher/toolcallmatcher.go).


<a id="glab-govern-command-reference"></a>

> **Help provenance — capture key `9b430a11f`:** official macOS arm64 glab v1.130.0; source commit `9b430a11f95ec78d87f19be071d1c381d8803630`; binary archive SHA-256 `5791b652e774e4eca85afba1ebfd9db8498138c3311e0ed0a39d19590311f232`. Adjacent `9b430a11f` markers preserve complete binary stdout except trailing spaces/tabs, including Fang headings and original product spelling. Existing legacy product-spelling normalization remains separately scoped; it is not byte-exact.

Use canonical `glab minder` commands. The hidden `glab govern` spelling remains compatible with existing installations. Read the [standalone safety and scope rules](../SKILL.md#safety-and-scope) before setup, uninstall, or transcript upload; help inspection authorizes none of them.

<a id="current-minder-commands"></a>

## minder

<!-- help-capture: 9b430a11f:67dfd4aa43b5 -->

```text

  Manage AI governance for external agents running against GitLab projects. Configure hooks and diagnose setup issues.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab minder <command> [command] [--flags]

  COMMANDS

    audit <command> [command]  Manage AI agent audit events and sessions. (EXPERIMENTAL)
    doctor                     Diagnose AI governance configuration, authentication, and hook setup. (EXPERIMENTAL)
    setup [--flags]            Configure this machine to record AI agent sessions. (EXPERIMENTAL)

  FLAGS

    -h --help                  Show help for this command.

```

## minder setup

<!-- help-capture: 9b430a11f:3c228b9cd430 -->

```text

  Configure the current machine for AI governance session capture.

  Choose the agents to sync with `--agents`. Without it, setup syncs the agents set up by an earlier run, or Claude Code
  if there are none. For each agent, setup installs:

  - Claude Code (`claude-code`): a Stop hook in `~/.claude/settings.json`, which syncs the session after every agent
  turn, and a SessionEnd hook, which syncs the session and marks it completed.
  - OpenCode (`opencode`), version 1.4 or later: a plugin in `~/.config/opencode/plugins/glab-govern.js` (under
  `$XDG_CONFIG_HOME` when it is set), which syncs the session every time it goes idle. OpenCode loads it for all your
  sessions, in every project. Later setups keep it up to date.
  - Codex (`codex`) and Cursor (`cursor`): nothing. The fallback periodic sync finds their sessions by scanning their
  transcripts in `~/.codex/sessions` and `~/.cursor/projects`, including sessions from before you enabled them, and
  uploads those from repositories on GitLab hosts you are logged in to with glab. Their sessions are marked completed
  once they have been idle for 24 hours.

  Setup also installs the fallback periodic sync: a launchd agent (`~/Library/LaunchAgents/com.gitlab.glab-govern-audit-
  sync.plist`) on macOS, or a systemd user timer (`~/.config/systemd/user/glab-govern-audit-sync.timer`) on Linux.

  The fallback periodic sync runs `glab minder audit sync --all` every 30 minutes, and on Linux also 5 minutes after
  boot, until you remove it. It uploads anything the hooks missed for sessions they have already recorded (see `glab
  minder audit sync --help` for what is uploaded), using your stored glab credentials and the glab configuration
  directory in use when you run setup. Each session goes to the project and host of the Git repository the agent ran in.
  It also marks sessions completed once they have been idle for 24 hours. It pauses sessions from agents that use hooks
  while those hooks are not installed. Pass `--no-fallback-sync` to install only the hooks and plugin, which Codex and
  Cursor cannot be synced without. The fallback periodic sync is not available on Windows.

  Run setup again with `--agents` to add agents. Agents set up by an earlier run stay set up, so to stop syncing an
  agent, run `--uninstall` and then set up the agents you want. Every setup prompt names the agents that are synced.

  Safe to run multiple times: existing hooks are not duplicated, and an existing fallback periodic sync job is replaced.
  Run `glab minder doctor` afterwards to verify the setup.

  Run `glab minder setup --uninstall` to remove everything setup installed: the hooks, the OpenCode plugin, the fallback
  periodic sync job, and Codex and Cursor session syncing. It also forgets the agents you set up, so the next setup
  starts with Claude Code again. Other hooks and settings in `~/.claude/settings.json`, and other OpenCode plugins, are
  left unchanged.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab minder setup [--flags]

  EXAMPLES

    # Sync Claude Code sessions, or the agents set up earlier
    $ glab minder setup

    # Sync OpenCode sessions
    $ glab minder setup --agents opencode

    # Sync Claude Code, OpenCode, and Codex sessions
    $ glab minder setup --agents claude-code,opencode,codex

    # Install only the hooks and plugin, without the fallback periodic sync
    $ glab minder setup --no-fallback-sync

    # Remove everything setup installed
    $ glab minder setup --uninstall

  FLAGS

    --agents            Agents to sync sessions from: claude-code, opencode, codex, cursor. Added to the agents set up by an earlier run. The OpenCode plugin runs for all your OpenCode sessions. Multiple agents can be comma-separated or specified by repeating the flag.
    -h --help           Show help for this command.
    --no-fallback-sync  Install only the hooks and plugin, without the fallback periodic sync job.
    --uninstall         Remove the hooks, the OpenCode plugin, and the fallback periodic sync job, and stop syncing Codex and Cursor sessions.
    -y --yes            Skip confirmation prompt.

```
## minder doctor

<!-- help-capture: 9b430a11f:2abf683d4dd2 -->

```text

  Check that AI governance is correctly configured on this machine.

  Verifies:

  - Authentication: glab is authenticated with a valid token
  - glab in PATH: the binary is findable so hooks will work
  - Agent session hooks: if Claude Code sessions are synced, the Stop and SessionEnd hooks are installed
  - OpenCode plugin: if OpenCode sessions are synced, the glab plugin is installed and up to date
  - API connectivity: can reach the GitLab API
  - Fallback periodic sync: whether the scheduled job is installed and loaded, whether the glab binary it runs still
  exists and is the same build as this glab, and the result of its last run

  Outputs a clear remediation command for any check that fails.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab minder doctor [--flags]

  EXAMPLES

    # Check AI agent governance configuration on this machine
    $ glab minder doctor

  FLAGS

    -h --help  Show help for this command.

```

## minder audit

<!-- help-capture: 9b430a11f:3957c274d521 -->

```text

  Manage audit events and sessions for external AI agents.
  Sync session data from local agent transcripts to GitLab.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab minder audit <command> [command] [--flags]

  COMMANDS

    sync [--flags]  Sync agent session data to GitLab. (EXPERIMENTAL)

  FLAGS

    -h --help       Show help for this command.

```

## minder audit sync

<!-- help-capture: 9b430a11f:5500efae9752 -->

```text

  Read new entries from the local agent transcript since the last sync and POST them to GitLab as audit events.

  The audit events contain the prompts you type, each tool call with its arguments (such as commands, file paths, and
  edits, replaced with a marker when over 8 KB), each tool call's outcome, duration, and error message, and the model
  and token usage of each response. Tool output and the text of responses are not sent.

  Before anything is sent, glab replaces common secret formats with a marker such as `[REDACTED:gitlab_token]`: GitLab,
  GitHub, Slack, npm and PyPI tokens, AWS, Google, Stripe, OpenAI and Anthropic API keys, JWTs, private keys,
  credentials in Authorization and token headers or under credential-like keys, and passwords in URLs. This is best
  effort: other secrets in prompts, commands, or file contents are sent as they are.

  When glab creates a session on GitLab, it also sends the glab version and the agent's version. A session that has
  never synced and has had no activity in the last 89 days is not uploaded, because GitLab does not accept events that
  old.

  Some agents record less:

  - OpenCode: prompts and responses are not sent, and a tool call's outcome is sent only if the call had finished when
  it was first synced.
  - Codex: a tool call's outcome is "completed", because Codex does not record whether it succeeded.
  - Cursor: only prompts and tool calls are sent, timed by the transcript's last modification, because Cursor records no
  results, token usage, timestamps, or version. A Cursor session is not synced if the files its tool calls read or write
  are outside the workspace glab finds, or if several directories match the workspace's name and those files don't show
  which, so that it is not uploaded to the wrong project.

  If a GitLab instance does not accept an agent's sessions yet, they are not uploaded, then or after the instance is
  upgraded. Sessions from after the upgrade are.

  Called by the Stop hook after every agent turn. Also used by the SessionEnd hook (with `--complete`) to mark the
  session as complete. The hooks also record the session's project, host, and transcript location so that `--all` can
  sync it later.

  Project is resolved from the Git remote of the current directory, or overridden with `-R/--repo`.

  With `--all`, syncs every session the hooks have recorded, each to the project and host it was recorded with. Sessions
  inactive for 24 hours are marked completed. Sessions from agents that use hooks are skipped while the glab hooks are
  missing, so removing the hooks pauses them. The fallback periodic sync installed by `glab minder setup` runs this, and
  `glab minder doctor` shows the result of its last run.

  Supports Claude Code, OpenCode, Codex, and Cursor sessions. OpenCode sessions are read with `opencode session export`,
  or `opencode export` before OpenCode 2. With `--all`, it also finds and syncs the sessions of Codex and Cursor, when
  they are enabled with `glab minder setup --agents`, by scanning their transcripts, for repositories on GitLab hosts
  glab is logged in to.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab minder audit sync [--flags]

  EXAMPLES

    # Sync the current agent session to GitLab
    $ glab minder audit sync

    # Sync and mark the session as completed
    $ glab minder audit sync --complete

    # Sync against a specific project
    $ glab minder audit sync -R my-group/my-project

    # Sync every recorded session that has unsynced activity
    $ glab minder audit sync --all

  FLAGS

    --all       Sync all sessions recorded by the hooks. Used by the fallback periodic sync.
    --complete  Mark the session as completed. Used by the SessionEnd hook.
    -h --help   Show help for this command.
    -R --repo   Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --silent    Suppress all output. Used when invoked from hooks.

```

## Legacy compatibility

All four legacy subcommand help outputs were compared with v1.130.0 using `glab help govern <subcommand>` and `glab help minder <subcommand>`. They match except for `govern` versus `minder` in the USAGE line; examples already use Minder. The parent descriptions differ, so both parent captures are retained.

## govern

<!-- help-capture: 9b430a11f:81efb50f2391 -->

```text

  Manage AI governance. (EXPERIMENTAL)

  USAGE

    glab govern <command> [command] [--flags]

  COMMANDS

    audit <command> [command]  Manage AI agent audit events and sessions. (EXPERIMENTAL)
    doctor                     Diagnose AI governance configuration, authentication, and hook setup. (EXPERIMENTAL)
    setup [--flags]            Configure this machine to record AI agent sessions. (EXPERIMENTAL)

  FLAGS

    -h --help                  Show help for this command.

```

## govern setup

See the complete [Minder setup help](#minder-setup). The legacy USAGE line uses `glab govern setup`; all other help content is identical.

## govern doctor

See the complete [Minder doctor help](#minder-doctor). The legacy USAGE line uses `glab govern doctor`; all other help content is identical.

## govern audit

See the complete [Minder audit help](#minder-audit). The legacy USAGE line uses `glab govern audit`; all other help content is identical.

## govern audit sync

See the complete [Minder audit sync help](#minder-audit-sync). The legacy USAGE line uses `glab govern audit sync`; all other help content is identical.
