---
name: glab-govern
description: Manage glab minder and legacy glab govern. Configure and diagnose GitLab AI agent governance hooks, fallback periodic sync, and explicitly approved Claude Code, OpenCode, Codex, or Cursor session audit uploads. Use for glab minder setup, govern doctor, and govern audit sync, including agent selection and uninstall. Triggers on AI agent governance, agent audit, session audit, Claude hooks, OpenCode audit, Codex audit, Cursor audit, fallback sync, govern setup, govern doctor, govern audit sync, govern uninstall.
---

# glab minder (glab-govern skill)

Historical complete help: [v1.135.0 parent, subcommand and alias captures](references/help-97b6c4d83.md). Historical captures below retain their original provenance.

Configure and operate GitLab's experimental AI agent governance support for external agents.

Historical captured help and immutable provenance: [command reference](references/help-206ebab4f.md). Older [command captures](references/commands.md) retain their original provenance and describe earlier interfaces.


## Off-window activity, effective jobs and policy groundwork

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

When the governance endpoint returns its specific 404 mentioning AI agent governance, sync treats AI Governance/external capture as off and advances past that activity rather than retaining it for later upload. Other 404s still fail/retry; they do not prove governance is off. The cursor is shared across project parts: another project's retry can retain those entries, allowing upload if governance is enabled meanwhile. Do not promise complete exclusion of all off-window activity or retroactively expand consent.

Folder attribution now uses glab's repository resolution: configured default remote, then upstream before origin, on authenticated GitLab hosts (including configured SSH aliases). Discovered Codex/Cursor sessions prefer their folder's current remotes; if the folder is gone or has no project, discovery can fall back to the remote recorded by the agent. Hook-recorded mappings and same-host/top-level-group boundaries remain. Review actual destinations, especially forks, before enabling discovery.

Fallback-job inspection follows launchd plist values and systemd ordering/reset/quoting rules, rather than treating raw file text as effective settings. Linux can ask `systemctl --user show` for the loaded service's Claude config environment; file fallback reads glab's unit and its own sorted drop-ins, rejects competing/shared overrides and unsupported `EnvironmentFile`, `UnsetEnvironment` or `PassEnvironment`, and does not model user-manager environment or unit aliases. Uncertainty is an error, not permission to overwrite shared settings. Setup propagates `CLAUDE_CONFIG_DIR` to the job. Replacement prevalidates values and stages files, but partial replacement/load/unload failures can leave changed files or the previous job running. Human-only setup/uninstall and upload approval remain required.

Policy snapshot fetching/saving and command/file normalization are internal groundwork in this tag: no command/hook calls the snapshot fetcher or matcher to enforce policy. Do not invent a snapshot CLI, claim setup installs a policy hook, or treat these changes as permission to alter security gates. The fetcher reads `projects/:path/security/policy_store/ai_tool_call_snapshot`, caps successful bodies at 4 MiB and validates schema, project and an explicit policies list. A 404 is ambiguous; failed fetches must retain a saved snapshot. Only an explicit empty policies list represents no policies. The writer uses owner-only atomic files under `tool-call-snapshots/<host>/<project>.json`; it does not make arbitrary writable/symlinked ancestors trustworthy.

The standalone normalization helpers preserve the original string and derive simple shell commands through supported prefixes, separators, substitutions and bounded nested scripts; file forms include cwd/home expansion, symlink/deepest-existing-parent resolution and macOS/Windows case variants. They do not execute shell text. Their existence is not active hook enforcement, universal shell parsing or a security boundary. Consent for actual audit uploads still covers prompts and tool arguments (including commands, paths and edits), outcomes/errors/duration, model/token usage, event IDs/timestamps and session identity/goal/version metadata. The event envelope also sends `session_id`; completion PATCH sends `status` and an available transcript `jsonl_sha256`. This checksum is additional uploaded metadata, not the transcript body. Redaction is best effort; response text and tool-output bodies are excluded, but errors and arguments can still contain sensitive content.

Source: [sync.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/audit/sync/sync.go), [parts.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/audit/sync/parts.go), [project.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/gaig/project.go), [fallbacksync.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/fallbacksync/fallbacksync.go), [systemd.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/fallbacksync/systemd.go), [setup.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/setup/setup.go), [fetch.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/policysnapshot/fetch.go), [policysnapshot.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/policysnapshot/policysnapshot.go), [command.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/toolcallmatcher/command.go), [filepath.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/toolcallmatcher/filepath.go), [events.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/audit/sync/events.go).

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

## Managed agent routing and session consent

Requires glab v1.132.0 or later for the behavior in this section. This is a source-backed summary; retained help captures keep their original immutable version and are not v1.132.0 binary verification.

`minder setup`, `doctor`, and `audit` remain built-in governance commands on supported platforms. Other arguments route to the managed `agent-client agent …`; execution of that client is supported only on Linux amd64/arm64. `minder update` and leading `--install`/`--update` manage the binary; `minder install` is instead a forwarded agent command. Installation, execution and governance setup/upload are separate approvals. Do not automatically install it, set auto-run/download preferences, or create agent trust/approval state.

Use `glab help minder` to inspect glab's own wrapper. `minder --help` can execute an already installed client, so it is not a glab-only inspection. Managed Minder downloads require a registry checksum; automatic compatibility is capped at major 1. A custom path skips managed checks. Registry metadata lookups are bounded to 15 seconds; failed update attempts are timestamped so ordinary repeated runs do not retry on every invocation. This does not authorize an update.

Fresh setup defaults to activity after each agent's first recorded setup, including only new turns of resumed sessions. `--include-history` explicitly includes the last 89 days for newly set-up agents; already recorded agents retain their prior scope. Earlier installations with no recorded setup time retain historical upload behavior until an approved setup runs again. Setup prompts describe local records (session IDs, transcript paths and sync positions), agents, changes and uploads; `--yes` consents to that full scope. Never infer consent from running another command or upgrading glab.

Cursor has no event timestamps: setup records existing transcript ends, and later appended activity is eligible. A copied chat with a new ID counts as new and can upload in full. Manual `audit sync --hook cursor` accepts Cursor stop/sessionEnd JSON and launches silent background sync; setup still does not install Cursor or Codex hooks. Cursor workspace mapping must be unambiguous; sessionEnd does not immediately complete a session (24-hour idle completion applies). Approve any separately installed hook and its upload scope.

Removing owned Claude hooks or the OpenCode plugin pauses even already-open sessions' single-session sync, as well as fallback sync. Uninstall removes local session records last, after removing the writers, and forgets setup times/selection; unreadable hook/plugin state can retain records for a later approved retry. This does not delete audit data already uploaded to GitLab. Active discovered sessions without a GitLab remote are reported as skipped. With glab v1.134.0+, per-entry routing is enabled as described above; earlier versions post each session to its recorded project. Audit event IDs use SHA-256-derived UUIDv8 instead of SHA-1 UUIDv5; consumers must not assume the older derivation or replay transcripts to migrate IDs. Shared redaction retains its best-effort limits; moving it to a shared module does not broaden secret coverage.

Source: [minder.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/commands/minder/minder.go), [minder.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/binarymgr/binaries/minder.go), [setup.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/commands/govern/setup/setup.go), [since_setup.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/commands/govern/audit/sync/since_setup.go), [hook.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/commands/govern/audit/sync/hook.go), [sync.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/commands/govern/audit/sync/sync.go), [parts.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/commands/govern/audit/sync/parts.go).

## Codex Stop-hook ingestion and sync limits

`minder audit sync --hook codex` accepts the JSON supplied on stdin by a Codex Stop hook, including the session ID, transcript path, and working directory. It starts a detached sync in the session's directory, prints nothing, and returns success even when hook input or background startup fails; success is not evidence of upload. It cannot be combined with `--all`, `--complete`, or `--repo`. Codex must already be enabled. Setup still configures Codex/Cursor as discovery-only agents and does not install a Codex hook; the existing fallback-sync requirements remain. A separately configured Stop hook needs explicit authorization for both the settings change and transcript upload scope.

Transcript readers retain each entry's working directory where the source provides it (including Codex turn context and tool-specific working directories). This is internal transcript metadata, not a promise of a new audit-event `cwd` field. Before glab v1.134.0, it did not enable automatic per-entry project routing; with v1.134.0+, entries follow the project-session routing and approval boundaries above. A session started without a GitLab remote is retained for diagnostics as unsynced. When it later gains a GitLab project, prior activity is skipped before recording that target; do not expect backfill of activity from the earlier folder.

Audit batching accounts for JSON-encoded size: up to 500 events, 4,500 JSON elements, and a 4 MiB request target below GitLab's 5 MB body limit. Large prompt content is truncated, oversized tool arguments are replaced, and event details have their own encoded-size limit. On supported JSON-limit errors, batches split; an individually unpostable event can be skipped and counted. With fallback sync installed, a hook leaves this work for fallback. Earlier successful batches remain posted and are deduplicated on replay. Use doctor/status to assess partial uploads; do not relax upload approval or manually resend entire transcripts.

## Credential redaction and audit schema

Credential-like JSON keys include names such as `OPENAI_API_KEY`, `PGPASSWORD`, `openaiApiKey`, and `accessToken` (camelCase/acronym word boundaries are recognized); pagination tokens and `PWD` holding a path are excluded. Text assignments to credential-like names are also redacted when their values match the length/content heuristic (at least eight characters and a digit); scanning a long value is bounded to 256 characters. Unknown formats, short values, and remaining suffixes can still leak. This does not make transcript upload safe by default or sanitize local files.

Audit events use Duo Agent Platform names such as `ai_tool_invoked`, `ai_tool_response_received`, `ai_tool_execution_failed`, `ai_user_input_received`, and `ai_llm_response_received`. Details use `agent_name`, `tool_args`, `content`, `content_length`, `model_name`, `prompt_token_count`, and `completion_token_count`; tool outcomes, namespace, call IDs, and duration remain. Consumers must use the current schema rather than assuming old key names. Approval still covers the actual prompts, arguments, and metadata uploaded.

## Command compatibility

Use `glab minder` for current operations. `glab govern` is a hidden compatibility command retained for existing hooks, OpenCode plugins, and periodic sync; do not rename installed `glab-govern` filenames or recreate services just to match the new command name. This standalone skill keeps its `glab-govern` installation name and covers both spellings. All existing setup, uninstall, historical-discovery, and transcript-upload approval gates still apply.

## OpenCode integration and diagnosis

After explicit approval, `glab minder setup --agents opencode` installs `~/.config/opencode/plugins/glab-govern.js` (or `$XDG_CONFIG_HOME/opencode/plugins/glab-govern.js`) for OpenCode 1.4 or later on macOS/Linux. OpenCode loads it for all sessions in every project and syncs each session when it goes idle. Sessions use their own GitLab host/project mappings. OpenCode 2 uses `opencode session export`; earlier supported releases use `opencode export`.

Later setup runs keep a previously selected glab-owned plugin current even if `opencode` is omitted. Only `setup --uninstall` removes it. A foreign file at the destination is not overwritten or removed; resolve it deliberately before an approved installation. `--no-fallback-sync` still installs/runs the plugin and does not remove an existing periodic job. Plugin installation and transcript uploads require approval independently of reading help or doctor output. Installation can partly succeed; inspect hooks, plugin, and job after any failure.

Doctor reports agent-neutral hook/session status, OpenCode detection and plugin state, and background sync outcomes. Project lookup 404s are reported separately as projects not found, not generic sync errors; sessions are retained for a later run. Deleted/inaccessible projects and missing job credentials can all cause this. Failed hosts without credentials are called out; an unreadable/locked keyring remains an error. When AI Governance is off, ask a group Owner or administrator to enable it; it is unavailable for personal projects on GitLab.com. Do not change project settings or upload a transcript merely to clear a diagnostic.

## Session and tool metadata

New governance sessions include `glab_version` and the transcript's `agent_version` when available. Claude Code records supply their version, Codex uses `session_meta.cli_version`, and OpenCode uses the export's `info.version`; Cursor supplies no version. Empty values and values longer than 255 characters after trimming are omitted. These are informational metadata, not proof of task success; this creation path does not send a separate version-metadata update for an existing session.

Codex tool-call events and their matched results include `tool_namespace` when present, and qualify the tool name as `<namespace>__<name>`. A trailing `__` separator is removed from the recorded namespace; an all-underscore namespace becomes empty. Built-in tools without a namespace retain their bare names. Treat this metadata as part of the approved transcript-upload scope, alongside prompts and tool arguments.

## Redaction and incomplete transcripts

Before upload, glab applies pattern-based redaction to session goals, user prompts, tool-result errors, and tool-call arguments. Valid JSON arguments are walked for recognized secrets in string values and keys; redacted arguments are re-encoded. Goal redaction happens before goal truncation. Recognized common secret formats are replaced with typed markers such as `[REDACTED:credential]`; unknown formats and sensitive content outside those patterns can remain. This is not a blanket secret-safety guarantee and does not scrub local transcript files. Review the upload scope and obtain approval even when redaction is enabled; never upload a transcript just to test the filter.

Claude Code JSONL parsing defers a final line without a newline, even if its JSON is already complete, so a later sync can read the finished entry. Earlier complete entries can still sync. Malformed newline-terminated JSON is still skipped; this is not recovery for arbitrary corrupt transcripts. A successful sync does not prove an unfinished final entry was uploaded. Do not modify an active transcript to force it through sync.

## Safety and scope

- Governance sync is an external data upload, not just local diagnostic logging. Uploaded data can include user prompts, tool-call arguments (commands, file paths, edits; replaced with a marker over 8 KB), outcomes/errors/durations, model, token usage, version metadata, and Codex tool namespaces. Tool output and response text are not uploaded. Pattern-based redaction reduces some exposure but does not guarantee these fields are free of secrets.
- On a fresh setup without an agent selection, `glab minder setup` selects Claude Code, installs its `Stop` and `SessionEnd` hooks in Claude Code's settings file (`$CLAUDE_CONFIG_DIR/settings.json` when set on v1.134.0+, otherwise `~/.claude/settings.json`), and installs a durable fallback periodic sync job on macOS/Linux. Later runs reuse the previously selected agents. Obtain approval for both the settings change and transcript upload scope before running setup.
- Use `--no-fallback-sync` to install selected hooks/plugins without installing or replacing the fallback job. By itself it does not remove an existing job or clear stored agents; verify those separately before treating the machine as hooks-only. The hooks still upload audit events. This is not a no-upload mode.
- `--agents codex,cursor` enables transcript discovery without agent hooks for repositories on GitLab hosts you are logged in to. Before glab v1.132.0, enabling these agents also uploads pre-existing sessions from the last 89 days and requires explicit approval for historical uploads. With glab v1.132.0 or later, the setup-time/history rules above apply; an older fallback-job binary can still use historical discovery, so inspect doctor version-drift diagnostics before approving the scope. Enabling these agents needs explicit approval for the selected upload times and all eligible repositories, not just the current checkout.
- This integration does not automatically govern Hermes. `--agents opencode` installs a global OpenCode plugin with upload scope across every OpenCode project; obtain explicit approval for that scope.
- Prefer `glab minder doctor` for read-only diagnosis. Help inspection does not authorize running setup, sync, uninstall, or changing host services.

## Setup and verification

```bash
# Inspect the experimental surface without changing settings or uploading transcripts
glab help minder
glab minder setup --help
glab minder audit sync --help
glab minder doctor
```

After reviewing the target host, visible GitLab actor, eligible repositories, and upload contents, have the user run exactly the approved setup scope in their own terminal:

```bash
# Previously selected agents (Claude Code on a fresh setup) plus fallback sync
glab minder setup

# Select Claude Code hooks without installing/replacing the job (existing agents/jobs remain)
glab minder setup --agents claude-code --no-fallback-sync

# Enable Codex and Cursor only within the approved upload scope (including history on older glab)
glab minder setup --agents codex,cursor
```

`--agents` accepts `claude-code`, `opencode`, `codex`, and `cursor`, comma-separated or repeated. Explicit selection adds to the existing hook/plugin and discovery lists; it never narrows the selection. On a fresh machine `--agents opencode` selects OpenCode without implicitly adding Claude Code. Omitting `--agents` reuses the recorded selection, defaulting to Claude Code only when no agents were set up. Setup also recognizes earlier installed hooks/plugins when no recorded selection exists.

`--agents opencode --no-fallback-sync` installs the selected plugin without installing/replacing the job. Explicit Codex/Cursor selection cannot be combined with `--no-fallback-sync`; they rely on the fallback job. A retained discovery-only selection without hooks/plugins is also rejected with that flag. If hooks/plugins and stored discovery already coexist, `--no-fallback-sync` can leave discovery and an existing job intact. It is never a way to narrow upload scope.

For v1.134.0+, the user must run setup/uninstall in their own terminal even after approval. Use `--yes` only after approving the complete retained and added upload scope. Existing hooks are not duplicated and ordinary setup replaces the fallback job. An empty `--agents ""` is invalid. To remove an agent, explicitly approve `setup --uninstall`, verify removal, then separately approve setup with exactly the desired agents. Uninstall forgets the selection, so the next setup without `--agents` defaults to Claude Code again. `--agents` and `--uninstall` are mutually exclusive. Inspect settings/plugin/job files and rerun `glab minder doctor` after changes. A failed fallback installation can leave the previous job removed while other installation steps remain; do not assume the “Setup complete” line means every component succeeded.

## Fallback periodic sync

On macOS, setup installs `~/Library/LaunchAgents/com.gitlab.glab-govern-audit-sync.plist`. On Linux it installs the user timer `~/.config/systemd/user/glab-govern-audit-sync.timer`. The fallback job runs `glab minder audit sync --all` every 30 minutes (also 5 minutes after boot on Linux) until removed. It uses stored credentials and the glab configuration directory selected at setup. Windows has no fallback periodic sync.

`--all` sends recorded/discovered activity to its eligible projects under the project-splitting rules above, not simply the current checkout or one `--repo` target. It marks sessions complete after 24 hours of inactivity. Claude Code sessions are paused while the glab Stop hook is missing; OpenCode sessions are paused while the glab plugin is missing. `doctor` reports fallback configuration, the last-run result, and whether the job's configured glab binary reports a different version from the running CLI. A drift warning recommends rerunning setup; that is a settings/job change requiring the same upload-scope approval, not an automatic repair.

A never-synced session inactive for 89 days is not uploaded. If an instance does not yet accept an agent's sessions, those sessions are skipped permanently; upgrading the instance does not backfill them, while sessions created after the upgrade are eligible.

## Manual audit sync

For current-session sync, first verify the intended actor, host, and project:

```bash
: "${GITLAB_HOST:?set GITLAB_HOST to the intended GitLab hostname}"
glab auth status --hostname "$GITLAB_HOST"
glab api --hostname "$GITLAB_HOST" user
# Upload only after the target and transcript scope have been approved
glab minder audit sync --repo "https://$GITLAB_HOST/my-group/my-project"
```

The initial/fallback target comes from `-R/--repo` when supplied (namespace path, full URL, or Git URL), otherwise the current checkout's Git remote; v1.134.0+ still splits recorded activity among eligible projects as described above. Do not run from an arbitrary checkout. Use `--complete` only when the session should be completed. `--silent` hides output for hooks; avoid it during initial verification. Do not use `--all` as a harmless connectivity test.

Agent limitations:
- OpenCode does not send prompts/responses; an outcome is included only if the tool call was complete when first synced.
- Codex tool outcomes are reported as `completed`, not proven successful.
- Cursor sends only prompts and tool calls, timed by transcript modification; it has no outcome/token/timestamp records. Ambiguous workspace mappings or file calls outside the inferred workspace cause that session to be skipped rather than uploaded to the wrong project.

## Uninstall and pause

```bash
# User runs in their own terminal after approving removal and discovery scope
glab minder setup --uninstall
```

Uninstall removes the installed Claude Code hooks, glab-owned OpenCode plugin, and fallback periodic job, and stops Codex/Cursor syncing; unrelated hooks and settings are preserved. With glab v1.132.0 or later it also removes local session records; older versions do not provide that cleanup. If settings cannot be read, removal of other components can still occur while hook removal fails. Review warnings, repair the settings, and rerun the approved uninstall before considering capture stopped. Verify the resulting settings, absence of the exact job, and `doctor` output. `--no-fallback-sync` is a hooks/plugin setup option, not a replacement for uninstalling an already-installed fallback job.

## Troubleshooting

- Missing hooks: inspect the settings file and the glab executable's non-interactive `PATH`; have the user rerun setup in their own terminal only within approved scope. With glab v1.134.0+, setup refuses detected coding-agent execution even with `--yes`; do not evade detection.
- Failed auth/connectivity: verify the intended actor using `glab auth status` and `glab api user`; never print tokens or upload a transcript just to test access.
- Unexpected uploads: inspect the fallback job, stored host credentials, agent list, and per-session repository mappings. Stop the approved job/hooks before changing credentials or project state.
- Wrong project or potentially sensitive prompts/arguments: stop before sync; do not treat outcome labels, omitted responses, or argument truncation as content redaction.

## Command reference

See [historical captured help](references/help-206ebab4f.md) for complete checksum-verified parent, setup, doctor, audit, and audit-sync help.
