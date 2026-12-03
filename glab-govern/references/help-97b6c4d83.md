# Captured glab-govern help

> **Immutable help provenance — capture key `97b6c4d83`:** official glab v1.135.0 darwin arm64 binary, source commit `97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f`; archive SHA-256 `23b8caeb479cc778580842160105880a5023ff29b562ce4d0f562c47c60e49e5`; executable SHA-256 `bc92ae0e16d3e5e3a9d41d184194dc8502463fa6b78ea314e15440a8ed228280`. Archive verified against the official release checksums. Explicit `glab help …` dispatch and version only, each in fresh credential-free HOME/config/cwd with update checks and telemetry disabled. Additional sandbox network denial was unavailable; enforced network isolation is not claimed. Complete stdout is preserved after removing trailing spaces/tabs only; uppercase Fang headings, blank lines, indentation, wrapping, truncation and spelling remain intact.

[Current operational guidance and compatibility minima](../SKILL.md) take precedence over older captures. This file records the version above; earlier files retain their own immutable provenance and documented canonical-spelling normalization, which is not byte-exact. Upstream command examples in these inert help captures do not authorize execution, credential/trust writes, installation, services, uploads or publication.

## glab minder

<!-- help-capture: 97b6c4d83:ad685be86fe5 -->

```text

  Manage AI governance for external agents and run the GitLab Endpoint Agent Platform (`agent-client`) through `glab`.

  The `setup`, `doctor`, and `audit` subcommands manage AI governance. Every other command and flag is forwarded
  verbatim to the managed `agent-client` binary, except the `glab`-owned `--install`, `--update`, and `--yes` flags and
  the `update` command. Run `glab help minder` to see them.

  `glab` downloads, verifies, and updates the managed binary for you on first use, then runs it. Running the agent-
  client is Linux-only for now.

  Configuration options:

  - `minder_cli_auto_run`: Skip the run confirmation prompt.
  - `minder_cli_auto_download`: Skip the download confirmation prompt.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab minder [command] [<command>] [--flags]

  EXAMPLES

    # Install the GitLab Endpoint Agent Platform into a coding agent
    $ glab minder install
    $ glab minder hook claude-code

    # Show the binary's own help and version
    $ glab minder --help
    $ glab minder version

    # Install or update the managed binary without running it
    $ glab minder --install
    $ glab minder update

  COMMANDS

    audit <command> [command]  Manage AI agent audit events and sessions. (EXPERIMENTAL)
    doctor                     Diagnose AI governance configuration, authentication, and hook setup. (EXPERIMENTAL)
    setup [--flags]            Configure this machine to record AI agent sessions. (EXPERIMENTAL)
    update [--flags]           Update the GitLab Endpoint Agent Platform binary to the latest version. (EXPERIMENTAL)

  FLAGS

    -h --help                  Show the agent client's help, or this text until the binary is installed.
    --install                  Install the agent client binary without running it.
    --update                   Check for and install updates to the binary. Same as the update command.
    -y --yes                   Skip confirmation prompts.

  ENVIRONMENT VARIABLES

    - `GLAB_MINDER_CLI_BINARY_PATH`: Use a local binary instead of the managed one. Skips
      download, version checks, and updates. Can also be set via the `minder_cli_binary_path`
      configuration key.
    - `GLAB_MINDER_CLI_AUTO_DOWNLOAD`: Set to `true` to download the binary without a
      prompt. Required to run in a non-interactive environment such as CI.
    - `GLAB_MINDER_CLI_AUTO_RUN`: Set to `true` to run the binary without a prompt.
      Required to run in a non-interactive environment such as CI.

```

## glab minder setup

<!-- help-capture: 97b6c4d83:91b1a05bdae1 -->

```text

  Configure the current machine for AI governance session capture.

  Choose the agents to sync with `--agents`. Without it, setup syncs the agents set up by an earlier run, or Claude Code
  if there are none. For each agent, setup installs:

  - Claude Code (`claude-code`): a Stop hook in `~/.claude/settings.json` (in `$CLAUDE_CONFIG_DIR` when it is set, which
  must then be an absolute path), which syncs the session after every agent turn, and a SessionEnd hook, which syncs the
  session and marks it completed.
  - OpenCode (`opencode`), version 1.4 or later: a plugin in `~/.config/opencode/plugins/glab-govern.js` (under
  `$XDG_CONFIG_HOME` when it is set), which syncs the session every time it goes idle. OpenCode loads it for all your
  sessions, in every project. Later setups keep it up to date.
  - Codex (`codex`) and Cursor (`cursor`): nothing. The fallback periodic sync finds their sessions by scanning their
  transcripts in `~/.codex/sessions` and `~/.cursor/projects`, and uploads those from repositories on GitLab hosts you
  are logged in to with glab. Their sessions are marked completed once they have been idle for 24 hours.

  Setup also installs the fallback periodic sync: a launchd agent (`~/Library/LaunchAgents/com.gitlab.glab-govern-audit-
  sync.plist`) on macOS, or a systemd user timer (`~/.config/systemd/user/glab-govern-audit-sync.timer`) on Linux.

  The fallback periodic sync runs `glab minder audit sync --all` every 30 minutes, and on Linux also 5 minutes after
  boot, until you remove it. It uploads anything the hooks missed for sessions they have already recorded (see `glab
  minder audit sync --help` for what is uploaded), using your stored glab credentials and the glab configuration
  directory in use when you run setup. It also marks sessions completed once they have been idle for 24 hours. It pauses
  sessions from agents that use hooks while those hooks are not installed. Pass `--no-fallback-sync` to install only the
  hooks and plugin, which Codex and Cursor cannot be synced without. The fallback periodic sync is not available on
  Windows.

  Each session goes to the project of the Git repository the agent runs in, split across projects in the same top-level
  group when it works in more than one.

  By default, glab uploads only what each agent does after you first set it up: not its sessions from before, and not
  the earlier turns of a session from before that you resume.

  Cursor records no times, so setup notes where each existing Cursor transcript ends, and only what is added to it
  afterwards is uploaded. A chat that Cursor copies under a new ID, for example when you duplicate it, counts as a new
  session and is uploaded in full.

  Pass `--include-history` to also upload activity from the last 89 days, including those sessions and turns, for the
  agents this setup sets up for the first time. For Cursor, that is every transcript changed in the last 89 days. An
  agent set up earlier keeps what it uploads, so to add its history, run `--uninstall` first. If you set up an agent
  with an earlier glab version, which did not record when, its activity from the last 89 days is still uploaded until
  you run setup again.

  Run setup again with `--agents` to add agents. Agents set up by an earlier run stay set up, so to stop syncing an
  agent, run `--uninstall` and then set up the agents you want. Every setup prompt names the agents that are synced.

  Safe to run multiple times: existing hooks are not duplicated, and an existing fallback periodic sync job is replaced.
  Run `glab minder doctor` afterwards to verify the setup.

  Run `glab minder setup --uninstall` to remove everything setup installed: the hooks, the OpenCode plugin, the fallback
  periodic sync job, and Codex and Cursor session syncing. It also removes glab's local records of your agent sessions
  and forgets the agents you set up and when, so the next setup starts with Claude Code again. Other hooks and settings
  in Claude Code's `settings.json`, and other OpenCode plugins, are left unchanged.

  Setup and uninstall are for a person to confirm. When glab detects that a coding agent runs glab, setup and uninstall
  refuse to run, with or without `--yes`, and the user must run them in their own terminal. glab detects agents from the
  environment variables they set, so glab does not detect an agent that sets no variables.

  glab can also prompt you to run setup. After a command in a repository whose GitLab project has AI Governance turned
  on, if Claude Code, Codex, Cursor, or OpenCode has run on this machine and setup has not, glab asks whether to run
  `glab minder setup` for those agents. glab asks only a person at an interactive terminal, with standard output on the
  terminal too. glab does not ask in CI/CD pipelines, or on Windows where setup cannot install the hooks. glab checks
  whether AI Governance is on in the background, at most once a day for each repository, or once an hour while GitLab
  does not answer, and asks from the next command after a check.

  `Yes` runs setup, which then asks you to confirm as usual. `Not now` makes glab ask again in 7 days, and `Never` stops
  glab from asking. Running `glab minder setup --uninstall` also puts off the prompt for 7 days.

  When glab detects that a coding agent runs glab instead, glab prints a line at most once a day for each repository
  that asks the agent to tell you to run setup in your own terminal. To turn off both, run `glab config set
  no_minder_prompt true`.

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

    # Also upload activity from the last 89 days, including sessions from before setup
    $ glab minder setup --include-history

    # Install only the hooks and plugin, without the fallback periodic sync
    $ glab minder setup --no-fallback-sync

    # Remove everything setup installed
    $ glab minder setup --uninstall

  FLAGS

    --agents            Agents to sync sessions from: claude-code, opencode, codex, cursor. Added to the agents set up by an earlier run. The OpenCode plugin runs for all your OpenCode sessions. Multiple agents can be comma-separated or specified by repeating the flag.
    -h --help           Show help for this command.
    --include-history   Also upload the activity from the last 89 days of the agents set up for the first time, including sessions from before setup and the earlier turns of sessions you resume.
    --no-fallback-sync  Install only the hooks and plugin, without the fallback periodic sync job.
    --uninstall         Remove the hooks, the OpenCode plugin, the fallback periodic sync job, and the local session records, and stop syncing Codex and Cursor sessions.
    -y --yes            Skip the confirmation prompt, and agree to what it would describe: the changes and, for setup, the uploads.

  ENVIRONMENT VARIABLES

    - `GLAB_NO_MINDER_PROMPT`: Set to `true` to stop glab from prompting you to run setup, and from asking coding agents to have you run setup. Overrides the `no_minder_prompt` configuration key.

```

## glab minder doctor

<!-- help-capture: 97b6c4d83:7b9ac29e1db1 -->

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
  - glab run by hooks: whether the glab that the Claude Code hooks, the OpenCode plugin, and the fallback sync job run
  still exists and has the minder command, and whether it is the same build as this glab. A hook that runs glab without
  a path finds it through the agent's PATH, which can differ from the PATH of your shell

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

## glab minder audit

<!-- help-capture: 97b6c4d83:e3734984d48e -->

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

## glab minder audit sync

<!-- help-capture: 97b6c4d83:7582f5d4dcf6 -->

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
  old. Activity from before an agent was set up with `glab minder setup` is not uploaded either, unless setup was run
  with `--include-history`.

  Some agents record less:

  - OpenCode: prompts and responses are not sent, and a tool call's outcome is sent only if the call had finished when
  it was first synced.
  - Codex: a tool call's outcome is "completed", because Codex does not record whether it succeeded.
  - Cursor: only prompts and tool calls are sent, timed by the transcript's last modification, because Cursor records no
  results, token usage, timestamps, or version. For a Cursor session that started before Cursor was set up, only what
  was added after setup is uploaded. A Cursor session is not synced if the files its tool calls read or write are
  outside the workspace glab finds, or if several directories match the workspace's name and those files don't show
  which, so that it is not uploaded to the wrong project.

  If a GitLab instance does not accept an agent's sessions yet, they are not uploaded, then or after the instance is
  upgraded. Sessions from after the upgrade are.

  Called by the Claude Code Stop hook after every agent turn. Also used by its SessionEnd hook (with `--complete`) to
  mark the session as complete. The hooks also record the session's project, host, folder, and transcript location so
  that `--all` can sync it later.

  With `--hook codex` or `--hook cursor`, reads the session from the JSON that a Codex Stop hook, or a Cursor stop or
  sessionEnd hook, gets on stdin, and syncs it with a glab started in the background, so the agent does not wait for the
  upload. It prints nothing, because the agent reads a hook's output as a reason to continue. The project is resolved
  from the session's directory, or for Cursor from the workspace folder that the transcript belongs to.

  In a Cursor workspace with several folders, glab uses the folder the workspace is named after, unless the session's
  tool calls point elsewhere, or otherwise the one folder the tool calls used. Until a turn shows which, the session is
  not synced. Cursor's sessionEnd hook does not mark a session as complete. A Cursor session is completed once it has
  been inactive for 24 hours.

  A session that works in several GitLab projects becomes one GitLab session in each of them, and each holds only the
  activity from its project. glab sends each prompt, tool call, and response to the project of the folder the agent was
  working in when it recorded it:

  - Claude Code records the folder of every entry, and follows a `cd`. Codex records it for every turn and shell call.
  OpenCode and Cursor record one folder for a session, so their sessions go to one project.
  - The folder is where the agent's shell was, not always the project it acted on. A command such as `cd ../other && git
  push`, `git -C`, an absolute path, or an API call counts towards the project of the folder the shell was in.
  - A folder the hooks ran in, and its subfolders in the same Git repository, go to the project the hooks resolved for
  it. Another folder goes to the project of its `origin` remote. Activity that records no folder goes to the project of
  the folder the hooks last ran in, or of `-R/--repo`.
  - Activity goes only to projects on the same GitLab host and in the same top-level group as the first project the
  session was recorded with, which does not change. Activity in other projects is not uploaded, so a session does not
  upload to another organization's project because the agent worked in a clone of it, even if its hooks ran there.
  - Activity in a folder without a GitLab project, such as your home folder, is not uploaded, then or later.
  - If a project does not accept the session, for example because AI governance is off there, while another project
  does, the activity in that project is not uploaded, then or later. If no project accepts the session, it is retried,
  so it uploads once governance is turned on.

  With `--all`, syncs every session the hooks have recorded, each to the projects of the folders it worked in. Sessions
  inactive for 24 hours are marked completed. A completed session that its agent resumes syncs again, and is marked
  completed again in the same way. Sessions from agents that use hooks are skipped while the glab hooks are missing, so
  removing the hooks pauses them, including an agent session that was already open and still runs them. The fallback
  periodic sync installed by `glab minder setup` runs this, and `glab minder doctor` shows the result of its last run.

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
    --hook      Read the session from the stdin of this agent's hook, and sync it in the background: codex, cursor. Used by the Codex and Cursor hooks.
    -R --repo   Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --silent    Suppress all output. Used when invoked from hooks.

```

## glab minder setup-prompt-check

<!-- help-capture: 97b6c4d83:cbc1d8c8392b -->

```text

  Find the GitLab project of the repository in <dir> from its origin remote, ask GitLab whether AI Governance is on for
  it, and save the answer for the offer to run glab minder setup. glab starts this command in the background, so it
  prints nothing.


  USAGE

    glab minder setup-prompt-check <dir> [--flags]

  EXAMPLES

    # Check the repository in the current folder
    glab minder setup-prompt-check "$PWD"

  FLAGS

    -h --help  Show help for this command.

```

## glab govern

<!-- help-capture: 97b6c4d83:37e7de2eb1c3 -->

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

## glab govern setup

<!-- help-capture: 97b6c4d83:52a5933cdce5 -->

```text

  Configure the current machine for AI governance session capture.

  Choose the agents to sync with `--agents`. Without it, setup syncs the agents set up by an earlier run, or Claude Code
  if there are none. For each agent, setup installs:

  - Claude Code (`claude-code`): a Stop hook in `~/.claude/settings.json` (in `$CLAUDE_CONFIG_DIR` when it is set, which
  must then be an absolute path), which syncs the session after every agent turn, and a SessionEnd hook, which syncs the
  session and marks it completed.
  - OpenCode (`opencode`), version 1.4 or later: a plugin in `~/.config/opencode/plugins/glab-govern.js` (under
  `$XDG_CONFIG_HOME` when it is set), which syncs the session every time it goes idle. OpenCode loads it for all your
  sessions, in every project. Later setups keep it up to date.
  - Codex (`codex`) and Cursor (`cursor`): nothing. The fallback periodic sync finds their sessions by scanning their
  transcripts in `~/.codex/sessions` and `~/.cursor/projects`, and uploads those from repositories on GitLab hosts you
  are logged in to with glab. Their sessions are marked completed once they have been idle for 24 hours.

  Setup also installs the fallback periodic sync: a launchd agent (`~/Library/LaunchAgents/com.gitlab.glab-govern-audit-
  sync.plist`) on macOS, or a systemd user timer (`~/.config/systemd/user/glab-govern-audit-sync.timer`) on Linux.

  The fallback periodic sync runs `glab minder audit sync --all` every 30 minutes, and on Linux also 5 minutes after
  boot, until you remove it. It uploads anything the hooks missed for sessions they have already recorded (see `glab
  minder audit sync --help` for what is uploaded), using your stored glab credentials and the glab configuration
  directory in use when you run setup. It also marks sessions completed once they have been idle for 24 hours. It pauses
  sessions from agents that use hooks while those hooks are not installed. Pass `--no-fallback-sync` to install only the
  hooks and plugin, which Codex and Cursor cannot be synced without. The fallback periodic sync is not available on
  Windows.

  Each session goes to the project of the Git repository the agent runs in, split across projects in the same top-level
  group when it works in more than one.

  By default, glab uploads only what each agent does after you first set it up: not its sessions from before, and not
  the earlier turns of a session from before that you resume.

  Cursor records no times, so setup notes where each existing Cursor transcript ends, and only what is added to it
  afterwards is uploaded. A chat that Cursor copies under a new ID, for example when you duplicate it, counts as a new
  session and is uploaded in full.

  Pass `--include-history` to also upload activity from the last 89 days, including those sessions and turns, for the
  agents this setup sets up for the first time. For Cursor, that is every transcript changed in the last 89 days. An
  agent set up earlier keeps what it uploads, so to add its history, run `--uninstall` first. If you set up an agent
  with an earlier glab version, which did not record when, its activity from the last 89 days is still uploaded until
  you run setup again.

  Run setup again with `--agents` to add agents. Agents set up by an earlier run stay set up, so to stop syncing an
  agent, run `--uninstall` and then set up the agents you want. Every setup prompt names the agents that are synced.

  Safe to run multiple times: existing hooks are not duplicated, and an existing fallback periodic sync job is replaced.
  Run `glab minder doctor` afterwards to verify the setup.

  Run `glab minder setup --uninstall` to remove everything setup installed: the hooks, the OpenCode plugin, the fallback
  periodic sync job, and Codex and Cursor session syncing. It also removes glab's local records of your agent sessions
  and forgets the agents you set up and when, so the next setup starts with Claude Code again. Other hooks and settings
  in Claude Code's `settings.json`, and other OpenCode plugins, are left unchanged.

  Setup and uninstall are for a person to confirm. When glab detects that a coding agent runs glab, setup and uninstall
  refuse to run, with or without `--yes`, and the user must run them in their own terminal. glab detects agents from the
  environment variables they set, so glab does not detect an agent that sets no variables.

  glab can also prompt you to run setup. After a command in a repository whose GitLab project has AI Governance turned
  on, if Claude Code, Codex, Cursor, or OpenCode has run on this machine and setup has not, glab asks whether to run
  `glab minder setup` for those agents. glab asks only a person at an interactive terminal, with standard output on the
  terminal too. glab does not ask in CI/CD pipelines, or on Windows where setup cannot install the hooks. glab checks
  whether AI Governance is on in the background, at most once a day for each repository, or once an hour while GitLab
  does not answer, and asks from the next command after a check.

  `Yes` runs setup, which then asks you to confirm as usual. `Not now` makes glab ask again in 7 days, and `Never` stops
  glab from asking. Running `glab minder setup --uninstall` also puts off the prompt for 7 days.

  When glab detects that a coding agent runs glab instead, glab prints a line at most once a day for each repository
  that asks the agent to tell you to run setup in your own terminal. To turn off both, run `glab config set
  no_minder_prompt true`.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab govern setup [--flags]

  EXAMPLES

    # Sync Claude Code sessions, or the agents set up earlier
    $ glab minder setup

    # Sync OpenCode sessions
    $ glab minder setup --agents opencode

    # Sync Claude Code, OpenCode, and Codex sessions
    $ glab minder setup --agents claude-code,opencode,codex

    # Also upload activity from the last 89 days, including sessions from before setup
    $ glab minder setup --include-history

    # Install only the hooks and plugin, without the fallback periodic sync
    $ glab minder setup --no-fallback-sync

    # Remove everything setup installed
    $ glab minder setup --uninstall

  FLAGS

    --agents            Agents to sync sessions from: claude-code, opencode, codex, cursor. Added to the agents set up by an earlier run. The OpenCode plugin runs for all your OpenCode sessions. Multiple agents can be comma-separated or specified by repeating the flag.
    -h --help           Show help for this command.
    --include-history   Also upload the activity from the last 89 days of the agents set up for the first time, including sessions from before setup and the earlier turns of sessions you resume.
    --no-fallback-sync  Install only the hooks and plugin, without the fallback periodic sync job.
    --uninstall         Remove the hooks, the OpenCode plugin, the fallback periodic sync job, and the local session records, and stop syncing Codex and Cursor sessions.
    -y --yes            Skip the confirmation prompt, and agree to what it would describe: the changes and, for setup, the uploads.

  ENVIRONMENT VARIABLES

    - `GLAB_NO_MINDER_PROMPT`: Set to `true` to stop glab from prompting you to run setup, and from asking coding agents to have you run setup. Overrides the `no_minder_prompt` configuration key.

```

## glab govern doctor

<!-- help-capture: 97b6c4d83:cb22719e49c3 -->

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
  - glab run by hooks: whether the glab that the Claude Code hooks, the OpenCode plugin, and the fallback sync job run
  still exists and has the minder command, and whether it is the same build as this glab. A hook that runs glab without
  a path finds it through the agent's PATH, which can differ from the PATH of your shell

  Outputs a clear remediation command for any check that fails.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab govern doctor [--flags]

  EXAMPLES

    # Check AI agent governance configuration on this machine
    $ glab minder doctor

  FLAGS

    -h --help  Show help for this command.

```

## glab govern audit

<!-- help-capture: 97b6c4d83:3f1f4be75a28 -->

```text

  Manage audit events and sessions for external AI agents.
  Sync session data from local agent transcripts to GitLab.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab govern audit <command> [command] [--flags]

  COMMANDS

    sync [--flags]  Sync agent session data to GitLab. (EXPERIMENTAL)

  FLAGS

    -h --help       Show help for this command.

```

## glab govern audit sync

<!-- help-capture: 97b6c4d83:8c95b629093a -->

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
  old. Activity from before an agent was set up with `glab minder setup` is not uploaded either, unless setup was run
  with `--include-history`.

  Some agents record less:

  - OpenCode: prompts and responses are not sent, and a tool call's outcome is sent only if the call had finished when
  it was first synced.
  - Codex: a tool call's outcome is "completed", because Codex does not record whether it succeeded.
  - Cursor: only prompts and tool calls are sent, timed by the transcript's last modification, because Cursor records no
  results, token usage, timestamps, or version. For a Cursor session that started before Cursor was set up, only what
  was added after setup is uploaded. A Cursor session is not synced if the files its tool calls read or write are
  outside the workspace glab finds, or if several directories match the workspace's name and those files don't show
  which, so that it is not uploaded to the wrong project.

  If a GitLab instance does not accept an agent's sessions yet, they are not uploaded, then or after the instance is
  upgraded. Sessions from after the upgrade are.

  Called by the Claude Code Stop hook after every agent turn. Also used by its SessionEnd hook (with `--complete`) to
  mark the session as complete. The hooks also record the session's project, host, folder, and transcript location so
  that `--all` can sync it later.

  With `--hook codex` or `--hook cursor`, reads the session from the JSON that a Codex Stop hook, or a Cursor stop or
  sessionEnd hook, gets on stdin, and syncs it with a glab started in the background, so the agent does not wait for the
  upload. It prints nothing, because the agent reads a hook's output as a reason to continue. The project is resolved
  from the session's directory, or for Cursor from the workspace folder that the transcript belongs to.

  In a Cursor workspace with several folders, glab uses the folder the workspace is named after, unless the session's
  tool calls point elsewhere, or otherwise the one folder the tool calls used. Until a turn shows which, the session is
  not synced. Cursor's sessionEnd hook does not mark a session as complete. A Cursor session is completed once it has
  been inactive for 24 hours.

  A session that works in several GitLab projects becomes one GitLab session in each of them, and each holds only the
  activity from its project. glab sends each prompt, tool call, and response to the project of the folder the agent was
  working in when it recorded it:

  - Claude Code records the folder of every entry, and follows a `cd`. Codex records it for every turn and shell call.
  OpenCode and Cursor record one folder for a session, so their sessions go to one project.
  - The folder is where the agent's shell was, not always the project it acted on. A command such as `cd ../other && git
  push`, `git -C`, an absolute path, or an API call counts towards the project of the folder the shell was in.
  - A folder the hooks ran in, and its subfolders in the same Git repository, go to the project the hooks resolved for
  it. Another folder goes to the project of its `origin` remote. Activity that records no folder goes to the project of
  the folder the hooks last ran in, or of `-R/--repo`.
  - Activity goes only to projects on the same GitLab host and in the same top-level group as the first project the
  session was recorded with, which does not change. Activity in other projects is not uploaded, so a session does not
  upload to another organization's project because the agent worked in a clone of it, even if its hooks ran there.
  - Activity in a folder without a GitLab project, such as your home folder, is not uploaded, then or later.
  - If a project does not accept the session, for example because AI governance is off there, while another project
  does, the activity in that project is not uploaded, then or later. If no project accepts the session, it is retried,
  so it uploads once governance is turned on.

  With `--all`, syncs every session the hooks have recorded, each to the projects of the folders it worked in. Sessions
  inactive for 24 hours are marked completed. A completed session that its agent resumes syncs again, and is marked
  completed again in the same way. Sessions from agents that use hooks are skipped while the glab hooks are missing, so
  removing the hooks pauses them, including an agent session that was already open and still runs them. The fallback
  periodic sync installed by `glab minder setup` runs this, and `glab minder doctor` shows the result of its last run.

  Supports Claude Code, OpenCode, Codex, and Cursor sessions. OpenCode sessions are read with `opencode session export`,
  or `opencode export` before OpenCode 2. With `--all`, it also finds and syncs the sessions of Codex and Cursor, when
  they are enabled with `glab minder setup --agents`, by scanning their transcripts, for repositories on GitLab hosts
  glab is logged in to.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab govern audit sync [--flags]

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
    --hook      Read the session from the stdin of this agent's hook, and sync it in the background: codex, cursor. Used by the Codex and Cursor hooks.
    -R --repo   Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --silent    Suppress all output. Used when invoked from hooks.

```

