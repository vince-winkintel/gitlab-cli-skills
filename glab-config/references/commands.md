# glab config help

Retained binary help fences are historical, unchanged, and retain their original provenance. New v1.140.0 behavior below is source-backed authored guidance, not a new capture.

## Ignored local host settings (glab v1.140.0+)

Configuration initialization now warns on stderr about nonempty local host/per-host keys and a copied `hosts:` mapping, listing sorted key names and the local file path without printing values. These settings remain ignored; the v1.139.0 host-scope rule is unchanged. The warning suggests `glab config edit --local` for removal, but performs no edit or migration. If the values were not yours, do not copy them into global config. Use a trusted environment or separate `GLAB_CONFIG_DIR` for a repository-specific identity, and inspect the effective credential/file precedence below before any approved write. The warning does not establish trust in the file, its symlinks or its ancestors.


Source (glab v1.140.0): [config_file.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/config/config_file.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/config/config.go), [config_set.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/config/set/config_set.go).


The retained help fences below are historical and unchanged; v1.139.0 behavior is described in authored source-backed sections.

## Host scope and effective destinations (glab v1.139.0+)

`host` and every per-host key (including token, API host, TLS, proxy, custom headers and registry domains) now skip repository-local configuration, as global-only executable and managed-state keys already do. An unscoped `config set host` or per-host key errors rather than widening a local choice. Use `host --global` for a global default and `--host <hostname>` for per-host settings; select a repository with a trusted remote or explicit `--repo`. Ignored local values are not deleted automatically. This does not make environment or global values trusted.

Before credential/config writes, resolve `glab config path` and `glab config path --dir` without displaying the file. Nonempty `GLAB_CONFIG_DIR` wins even if its file does not exist; otherwise an existing `~/.config/glab-cli/config.yml` wins, then the platform XDG user directory. Reads may fall through to system `XDG_CONFIG_DIRS`; persistence still targets the user directory from `ConfigDir()`, not a system defaults file. Global and per-host writes use that effective `config.yml`, with sibling temporary-file replacement. Local eligible settings use the Git common directory's `glab-cli/config.yml`, unless an existing legacy per-worktree file takes precedence. Inspect actual paths, symlinks, ancestors and credential consumers privately before approving access.

Environment lookup uses the **first nonempty** listed value: host `GITLAB_HOST`, `GITLAB_URI`, `GL_HOST`; access token `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN`, `OAUTH_TOKEN`. For `artifact_central_domains` (v1.139.0+), check `GLAB_ARTIFACT_CENTRAL_DOMAINS` then `ARTIFACT_CENTRAL_DOMAINS`. Through v1.138.0, `artifact_registry_domains` instead uses `GLAB_ARTIFACT_REGISTRY_DOMAINS` then `ARTIFACT_REGISTRY_DOMAINS`. The old names are not aliases in v1.139.0; the Docker helper reads domain mappings from the global file, not these variables. Empty values do not mask later aliases. `GLAB_PROXY` overrides API proxy configuration. Environment lookup can be disabled by specific credential clients, notably Docker; do not apply generic precedence to those paths. `--global` get reads the global configuration rather than environment/local overrides. Never put token values in `config set` argv examples.

Source: [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/schema.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/config.go), [config_file.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/config_file.go), [config_set.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/config/set/config_set.go), [config_get.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/config/get/config_get.go).


## Unified global-only program settings

The v1.137.0 source folds the internal `RunsProgram` classification into `GlobalOnly`. It preserves the v1.133.0+ restriction: repository-local `editor` (including aliases), `browser`, `glab_pager` and managed binary paths cannot select executables; reads skip local values and `config set` routes these settings to global configuration. This refactor does not raise that compatibility minimum or make environment/global executable values trusted.

Inside a repository, an implicit global write now uses the common “always stored in the global configuration” notice. Outside a repository there is no routing warning; an absent warning does not mean a local write. Host-scoped/explicit-global validation, environment fallback, existing managed-state keys and approval for persistent executable selections remain unchanged.

Source: [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/config/schema.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/config/config.go), [config_set.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/config/set/config_set.go).


## OAuth issuing-client metadata

With glab v1.136.0+, `client_id` is optional for self-managed/Dedicated instances providing glab's built-in OAuth application (seeded by GitLab 19.7+). Custom public IDs still override it there. Hidden `oauth2_issuing_client_id` is CLI-managed per-host string state, not a user-settable option: login/refresh tracks the issuing app to keep refresh compatible. Do not manually rewrite it or clear credentials to change application selection. See the auth skill for older-token migration and fallback.

Source: [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/config/schema.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/oauth2/config.go).


Historical complete help: [v1.135.0 captures](help-97b6c4d83.md). Older help fences below are historical; their bytes and normalization are retained.

## Minder setup-offer configuration

With glab v1.135.0+, `no_minder_prompt` (default false) and hidden `minder_prompt_snoozed_at` live in global configuration: local values are ignored and unscoped `config set` routes writes globally. `GLAB_NO_MINDER_PROMPT` controls the opt-out; the snooze stores an RFC3339 timestamp for seven days. Answering `Never` persists global `no_minder_prompt=true`; `Not now`, an interrupted prompt, or `glab minder setup --uninstall` snoozes the offer for seven days. If saving `Never` fails, glab reports the failure and the seven-day snooze remains. This controls setup offers, not consent for managed binaries or transcript uploads. Detected agents must still refer setup to the human.

Use schema names rather than deriving keys from command names: legacy `govern` does not imply accepted `govern_cli_*` keys, and `no_minder_prompt` is separate from `no_prompt`. Unknown keys are rejected by `config set`; hidden state keys need not appear in help. Environment aliases and runtime parsing can differ, as documented below; do not infer `GLAB_` names for every key or assume a schema-listed variable controls every caller.

Source: [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/config/schema.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/config/config.go), [config_set.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/config/set/config_set.go), [setupprompt.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/govern/setupprompt/setupprompt.go).


> **Help provenance — capture key `9b430a11f`:** official macOS arm64 glab v1.130.0; source commit `9b430a11f95ec78d87f19be071d1c381d8803630`; binary archive SHA-256 `5791b652e774e4eca85afba1ebfd9db8498138c3311e0ed0a39d19590311f232`. Adjacent `9b430a11f` markers preserve complete binary stdout except trailing spaces/tabs, including Fang headings and original product spelling. Existing legacy product-spelling normalization remains separately scoped; it is not byte-exact.

> **Help provenance.** An adjacent `help-capture` marker selects its matching key in the list below; an explicit per-block capture label applies only when no marker is present. Historical unmarked notes never override either selector. Keyed captures use checksum-verified official macOS arm64 glab binaries. Complete renderer output is preserved except trailing spaces/tabs: indentation, blank lines, heading/flag casing, product spelling (including `Gitlab`), examples, wrapping, and truncation are unchanged. Unmarked legacy captures retain their individually stated provenance.
>
> - `519ea19f7`: glab v1.128.0; source commit `519ea19f7d3e9c701a4063f277ae27254bbafdad`; binary archive SHA-256 `541cdde6a0f706b4b69fed9fb558b421a361f63408d072d78ffdf304aee04248`.

## config

<!-- help-capture: 9b430a11f:7ac280f95d44 -->

```text

  Manage key/value strings.

  Current respected settings:

  - `api_host`: Configure host for API endpoint. Defaults to the host itself. Also accepted as: `gitlab_api_host`.
  Scoped per host; set it with `--host`. Environment variable: `GITLAB_API_HOST`.
  - `api_protocol`: What protocol to use to access the API endpoint. Supported values: `http`, `https`. Scoped per host;
  set it with `--host`. Environment variables, first one set wins: `GLAB_API_PROTOCOL`, `API_PROTOCOL`.
  - `artifact_registry_domains`: The domains of associated Artifact Registries. These are used to configure the Docker
  credential helper. Only list a domain here if it is actually backed by GitLab Artifact Registry: the credential helper
  tries this key first, and a successful token exchange is used as-is, with no fallback to container_registry_domains. A
  container-registry domain listed here by mistake gets an artifact-registry token the registry rejects, and `docker
  pull` hard-fails. Scoped per host; set it with `--host`. Environment variables, first one set wins:
  `GLAB_ARTIFACT_REGISTRY_DOMAINS`, `ARTIFACT_REGISTRY_DOMAINS`.
  - `branch_prefix`: Prefix used by `glab stack` when naming generated branches. Defaults to the current user's username
  (from `os/user.Current`), falling back to `glab-stack` if unavailable. Environment variables, first one set wins:
  `GLAB_BRANCH_PREFIX`, `BRANCH_PREFIX`.
  - `browser`: What browser glab should run when opening links. This global config cannot be overridden by hostname.
  Environment variables, first one set wins: `GLAB_BROWSER`, `BROWSER`.
  - `ca_cert`: Path to a CA certificate (PEM) used to verify the GitLab server's TLS certificate. glab dependency-
  firewall commands also trust it for package registries and outbound proxies. Useful for self-signed or private
  certificate authorities. Scoped per host; set it with `--host`. Environment variables, first one set wins:
  `GLAB_CA_CERT`, `CA_CERT`.
  - `check_update`: Allow glab to automatically check for updates and notify you when there are new updates. Setting the
  environment variable to true also forces a check, bypassing the once-a-day interval. Environment variables, first one
  set wins: `GLAB_CHECK_UPDATE`, `CHECK_UPDATE`.
  - `client_cert_password`: Password that decrypts a PKCS#12 client_cert. Stored in the operating system's keyring when
  use_keyring is true. Scoped per host; set it with `--host`. Environment variable: `GLAB_CLIENT_CERT_PASSWORD`.
  - `client_cert`: Path to a client certificate used for mutual TLS authentication. Use a PEM or DER certificate with
  client_key, or a PKCS#12 bundle (.p12, .pfx) and leave client_key unset. Scoped per host; set it with `--host`.
  Environment variables, first one set wins: `GLAB_CLIENT_CERT`, `CLIENT_CERT`.
  - `client_id`: OAuth application client ID. Required when authenticating with OAuth against a self-managed GitLab
  instance. Scoped per host; set it with `--host`. Environment variable: `GITLAB_CLIENT_ID`.
  - `client_key`: Path to the private key (PEM or DER, in PKCS#8, PKCS#1, or EC format) that matches client_cert. Leave
  unset when client_cert is a PKCS#12 bundle. Scoped per host; set it with `--host`. Environment variables, first one
  set wins: `GLAB_CLIENT_KEY`, `CLIENT_KEY`.
  - `color`: Set whether glab colors its output. Available options are [auto, never, always]. `auto` detects whether the
  output is a terminal. This key takes precedence over the NO_COLOR environment variable; NO_COLOR applies when this is
  `auto` (or unset). Environment variable: `GLAB_COLOR`.
  - `container_registry_domains`: The domains of associated container registries. These are used to configure the Docker
  credential helper. Scoped per host; set it with `--host`. Environment variables, first one set wins:
  `GLAB_CONTAINER_REGISTRY_DOMAINS`, `CONTAINER_REGISTRY_DOMAINS`.
  - `custom_headers`: Custom HTTP headers to add to all HTTP requests made by glab. Each header must use exactly one of
  value, valueFromEnv, or valueFromCommand. A command must print the complete header value on one line. glab runs it
  once for each process. Scoped per host; set it with `--host`.
  - `debug`: Output more logging information, including underlying Git commands, expanded aliases, and DNS error
  details. Environment variable: `GLAB_DEBUG`.
  - `display_hyperlinks`: Whether or not to display hyperlinks in terminal output. Defaults to true (enabled for TTYs).
  Set to false to disable. Force hyperlinks in non-TTY environments by setting FORCE_HYPERLINKS=1. Environment
  variables, first one set wins: `GLAB_DISPLAY_HYPERLINKS`, `DISPLAY_HYPERLINKS`.
  - `duo_cli_auto_download`: Automatically download Duo CLI binary without prompting (true/false). Environment
  variables, first one set wins: `GLAB_DUO_CLI_AUTO_DOWNLOAD`, `DUO_CLI_AUTO_DOWNLOAD`.
  - `duo_cli_auto_run`: Automatically run GitLab Duo CLI without prompting (true/false). Set to true to skip the
  confirmation prompt. Environment variables, first one set wins: `GLAB_DUO_CLI_AUTO_RUN`, `DUO_CLI_AUTO_RUN`.
  - `editor`: What editor glab should run when creating issues, merge requests, etc. This global config cannot be
  overridden by hostname. Also accepted as: `visual`, `glab_editor`. Environment variables, first one set wins:
  `GLAB_EDITOR`, `VISUAL`, `EDITOR`.
  - `git_protocol`: What protocol to use when performing Git operations. Supported values: `ssh`, `https`. Environment
  variables, first one set wins: `GLAB_GIT_PROTOCOL`, `GIT_PROTOCOL`.
  - `glab_pager`: Your desired pager command to use, such as `less -R`. Takes precedence over the PAGER environment
  variable. GLAB_PAGER takes precedence over both. Environment variable: `GLAB_PAGER`.
  - `glamour_style`: Set your desired Markdown renderer style. Available options are [auto, dark, light, notty]. `auto`
  detects your terminal's background color. To set a custom style, refer to
  https://github.com/charmbracelet/glamour#styles. Environment variables, first one set wins: `GLAB_GLAMOUR_STYLE`,
  `GLAMOUR_STYLE`.
  - `host`: Default GitLab hostname to use. Inside a repository, a Git remote on another host takes precedence over the
  config key. A host from an environment variable, such as `GITLAB_HOST`, always wins, and glab errors if no remote
  matches it. Also accepted as: `gitlab_host`, `gitlab_uri`, `gl_host`. Environment variables, first one set wins:
  `GITLAB_HOST`, `GITLAB_URI`, `GL_HOST`.
  - `job_token`: CI job token used for Job-Token authentication. Typically populated automatically from CI_JOB_TOKEN
  when CI auto-login is enabled. Scoped per host; set it with `--host`.
  - `no_prompt`: Set to true (1) to disable prompts, or false (0) to enable them. Also accepted as: `prompt_disabled`.
  Environment variables, first one set wins: `GLAB_NO_PROMPT`, `NO_PROMPT`, `PROMPT_DISABLED`.
  - `notify_skill_updates`: Show a notice when an installed agent skill (bundled or remote) has updates available.
  Environment variable: `GLAB_NOTIFY_SKILL_UPDATES`.
  - `orbit_cli_auto_download`: Automatically download the GitLab Orbit CLI binary without prompting (true/false).
  Environment variables, first one set wins: `GLAB_ORBIT_CLI_AUTO_DOWNLOAD`, `ORBIT_CLI_AUTO_DOWNLOAD`.
  - `orbit_cli_auto_run`: Automatically run the GitLab Orbit CLI without prompting (true/false). Set to true to skip the
  confirmation prompt. Environment variables, first one set wins: `GLAB_ORBIT_CLI_AUTO_RUN`, `ORBIT_CLI_AUTO_RUN`.
  - `proxy`: Custom proxy for this host. Overrides environment proxy settings when set. Scoped per host; set it with `--
  host`. Environment variable: `GLAB_PROXY`.
  - `remote_alias`: Name of the `git remote` that points at the GitLab repository. Used to resolve which remote to
  operate against when multiple are configured. Also accepted as: `git_remote_url_var`, `git_remote_alias`,
  `remote_nickname`, `git_remote_nickname`. Environment variables, first one set wins: `GLAB_REMOTE_ALIAS`,
  `GIT_REMOTE_URL_VAR`, `GIT_REMOTE_ALIAS`, `REMOTE_ALIAS`, `REMOTE_NICKNAME`, `GIT_REMOTE_NICKNAME`.
  - `show_whats_new`: Show a one-time post-upgrade banner pointing at `glab whatsnew` when a new version is detected.
  Environment variable: `GLAB_SHOW_WHATS_NEW`.
  - `skip_tls_verify`: Skip TLS certificate verification when talking to this host (true/false). Empty is treated as
  false. Use only for development; do not enable in production. Scoped per host; set it with `--host`. Environment
  variables, first one set wins: `GLAB_SKIP_TLS_VERIFY`, `SKIP_TLS_VERIFY`.
  - `ssh_host`: Alternate hostname for SSH Git operations (e.g., `ssh.example.com` or `git.example.com`). Use this when
  SSH uses a different hostname than HTTP/API operations. Only affects SSH cloning and Git operations. Also accepted as:
  `gitlab_ssh_host`. Scoped per host; set it with `--host`. Environment variable: `GITLAB_SSH_HOST`.
  - `subfolder`: Subfolder where GitLab is installed (e.g., `gitlab` for https://example.com/gitlab/). Use this when
  GitLab is hosted at a subfolder rather than domain root. Supports nested paths (e.g., `apps/gitlab` for
  https://example.com/apps/gitlab/). Slashes are automatically trimmed, so `gitlab`, `/gitlab`, and `gitlab/` are
  equivalent. Only applies to HTTP/HTTPS operations (API and Git clone). Also accepted as: `gitlab_subfolder`. Scoped
  per host; set it with `--host`. Environment variable: `GITLAB_SUBFOLDER`.
  - `telemetry`: Set to false (0) to disable sending usage data to your GitLab instance or true (1) to enable. See
  https://docs.gitlab.com/administration/settings/usage_statistics/ for more information. Environment variable:
  `GLAB_SEND_TELEMETRY`.
  - `token`: Your GitLab access token. To get one, read https://docs.gitlab.com/user/profile/personal_access_tokens/. A
  token set through an environment variable is sent only to the host named by `GITLAB_HOST` (or the `host` configuration
  key) or `GITLAB_REPO`, and to hosts already present in your configuration file. A host named only in a command
  argument receives no token. Also accepted as: `gitlab_token`, `oauth_token`. Scoped per host; set it with `--host`.
  Environment variables, first one set wins: `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN`, `OAUTH_TOKEN`.
  - `use_keyring`: Store the host's credentials in the operating system's keyring (true/false). Set automatically by
  `glab auth login`, which defaults to `true` when a keyring backend is available. Empty is treated as false (plaintext
  file storage). Scoped per host; set it with `--host`. Environment variables, first one set wins: `GLAB_USE_KEYRING`,
  `USE_KEYRING`.

  Configuration file locations follow the XDG Base Directory specification.
  For the full search order and platform-specific paths, see configuration.


  USAGE

    glab config [command] [--flags]

  COMMANDS

    edit [--flags]               Opens the glab configuration file.
    get <key> [--flags]          Prints the value of a given configuration key.
    path [--flags]               Print the location of the global configuration file.
    set <key> <value> [--flags]  Updates configuration with the value of a given key.

  FLAGS

    -g --global                  Use global config file.
    -h --help                    Show help for this command.

```

## config edit

<!-- help-capture: 519ea19f7:4b622b833b95 -->

```text

  The command uses the following order when choosing the editor to use:

  1. `glab_editor` field in the configuration file.
  1. `VISUAL` environment variable.
  1. `EDITOR` environment variable.


  USAGE

    glab config edit [--flags]

  EXAMPLES

    # Open the configuration file with the default editor
    glab config edit

    # Open the configuration file with vim
    EDITOR=vim glab config edit

    # Set vim to be used for all future 'glab config edit' invocations
    glab config set editor vim
    glab config edit

    # Open the local configuration file with the default editor
    glab config edit -l

  FLAGS

    -h --help   Show help for this command.
    -l --local  Open '.git/glab-cli/config.yml' file instead of the global '~/.config/glab-cli/config.yml' file.

```

## config get

<!-- help-capture: 519ea19f7:d00a857dbad7 -->

```text

  By default, the lookup order is: environment variables, then the local
  repository configuration, then the global configuration. Use `--global` to
  read only from the global configuration file, or `--host` to read a
  per-host setting.

  If the key is not set, nothing is printed.


  USAGE

    glab config get <key> [--flags]

  EXAMPLES

    $ glab config get editor
    vim

    $ glab config get glamour_style
    notty

  FLAGS

    -g --global  Read from global config file (~/.config/glab-cli/config.yml). (default checks 'Environment variables → Local → Global')
    -h --help    Show help for this command.
    --host       Get per-host setting.

```

## config path

<!-- help-capture: 9b430a11f:b55cec30feab -->

```text

  Print where `glab` reads and writes its global configuration. The location depends on the platform and whether a
  legacy configuration directory exists, so use this command instead of hard-coding a path.

  The command prints the path even if the file does not exist yet, so it is safe to run before the first `glab auth
  login`.

  Use `--dir` to print the parent directory. Grant write access to that directory rather than to `config.yml` alone,
  because `glab` writes a temporary file in that directory first and then replaces `config.yml` with it.

  Repository-local settings live in the repository's `.git/glab-cli/config.yml` and this command does not report them.

  If no user configuration file exists, `glab` falls back to a read-only system-wide one. This command always reports
  the user location.

  Your own configuration file must not be readable by anyone else, so it needs mode `600`. A system-wide one, in a
  directory listed in `XDG_CONFIG_DIRS`, is read whatever its read permissions, but is refused if it is writable by
  group or others.


  USAGE

    glab config path [--flags]

  EXAMPLES

    # Print the path to the global configuration file
    glab config path

    # Print the directory that holds the configuration file
    glab config path --dir

    # Open the configuration file in an editor
    $EDITOR "$(glab config path)"

  FLAGS

    --dir      Print the configuration directory instead of the configuration file.
    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    GLAB_CONFIG_DIR: Set to a directory path to override the global configuration location.

```

## config set

<!-- help-capture: 519ea19f7:75a12dcfd51e -->

```text

  Use `glab config set --global` to write to the global configuration.
  Specifying the `--host` flag also saves to the global configuration file.

  Keys that glab manages for itself are always written to the global
  configuration, even without `--global`.


  USAGE

    glab config set <key> <value> [--flags]

  EXAMPLES

    glab config set editor vim
    glab config set token xxxxx --host gitlab.com
    glab config set check_update false --global

  FLAGS

    -g --global  Write to global '~/.config/glab-cli/config.yml' file rather than the repository's '.git/glab-cli/config.yml' file.
    -h --help    Show help for this command.
    --host       Set per-host setting.

```
