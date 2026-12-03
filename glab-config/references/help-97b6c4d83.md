# Captured glab-config help

> **Immutable help provenance — capture key `97b6c4d83`:** official glab v1.135.0 darwin arm64 binary, source commit `97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f`; archive SHA-256 `23b8caeb479cc778580842160105880a5023ff29b562ce4d0f562c47c60e49e5`; executable SHA-256 `bc92ae0e16d3e5e3a9d41d184194dc8502463fa6b78ea314e15440a8ed228280`. Archive verified against the official release checksums. Explicit `glab help …` dispatch and version only, each in fresh credential-free HOME/config/cwd with update checks and telemetry disabled. Additional sandbox network denial was unavailable; enforced network isolation is not claimed. Complete stdout is preserved after removing trailing spaces/tabs only; uppercase Fang headings, blank lines, indentation, wrapping, truncation and spelling remain intact.

[Current operational guidance and compatibility minima](../SKILL.md) take precedence over older captures. This file records the version above; earlier files retain their own immutable provenance and documented canonical-spelling normalization, which is not byte-exact. Upstream command examples in these inert help captures do not authorize execution, credential/trust writes, installation, services, uploads or publication.

## glab config

<!-- help-capture: 97b6c4d83:1d003ea8842e -->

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
  - `browser`: What browser glab should run when opening links. This global config cannot be overridden by hostname. A
  repository's local configuration cannot set it. Environment variables, first one set wins: `GLAB_BROWSER`, `BROWSER`.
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
  client_key, or a PKCS#12 bundle (.p12, .pfx) and leave client_key unset. glab dependency-firewall commands also
  present it to an https:// outbound proxy, never to package registries. Scoped per host; set it with `--host`.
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
  overridden by hostname. A repository's local configuration cannot set it. Also accepted as: `visual`, `glab_editor`.
  Environment variables, first one set wins: `GLAB_EDITOR`, `VISUAL`, `EDITOR`.
  - `git_protocol`: What protocol to use when performing Git operations. Supported values: `ssh`, `https`. Environment
  variables, first one set wins: `GLAB_GIT_PROTOCOL`, `GIT_PROTOCOL`.
  - `glab_pager`: Your desired pager command to use, such as `less -R`. Takes precedence over the PAGER environment
  variable. GLAB_PAGER takes precedence over both. A repository's local configuration cannot set it. Environment
  variable: `GLAB_PAGER`.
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
  - `minder_cli_auto_download`: Automatically download the GitLab Endpoint Agent Platform binary without prompting
  (true/false). Environment variables, first one set wins: `GLAB_MINDER_CLI_AUTO_DOWNLOAD`, `MINDER_CLI_AUTO_DOWNLOAD`.
  - `minder_cli_auto_run`: Automatically run the GitLab Endpoint Agent Platform without prompting (true/false). Set to
  true to skip the confirmation prompt. Environment variables, first one set wins: `GLAB_MINDER_CLI_AUTO_RUN`,
  `MINDER_CLI_AUTO_RUN`.
  - `no_minder_prompt`: In a project with AI Governance turned on, set to true to stop glab from prompting you to run
  `glab minder setup` after a command, and from asking coding agents to have you run setup. Answering `Never` to the
  prompt also sets it to true. Environment variable: `GLAB_NO_MINDER_PROMPT`.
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
  Not shown when standard error is not a terminal, or when `CI` or `GITLAB_CI` is true. Set `GLAB_SHOW_WHATS_NEW=false`
  to turn it off. Environment variable: `GLAB_SHOW_WHATS_NEW`.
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

## glab config get

<!-- help-capture: 97b6c4d83:d6758cdbb0df -->

```text

  By default, the lookup order is: environment variables, then the local repository configuration, then the global
  configuration. Use `--global` to read only from the global configuration file, or `--host` to read a per-host setting.

  Keys that glab manages for itself, and keys that name a program glab runs (`editor`, `browser`, `glab_pager`), skip
  the local repository configuration.

  If the key is not set, nothing is printed.


  USAGE

    glab config get <key> [--flags]

  EXAMPLES

    $ glab config get editor
    vim

    $ glab config get glamour_style
    notty

  FLAGS

    -g --global  Read from global config file (~/.config/glab-cli/config.yml).
    -h --help    Show help for this command.
    --host       Get per-host setting.

```

## glab config set

<!-- help-capture: 97b6c4d83:13d3e6f1a832 -->

```text

  Use `glab config set --global` to write to the global configuration.
  Specifying the `--host` flag also saves to the global configuration file.

  Keys that glab manages for itself, and keys that name a program glab runs (`editor`, `browser`, `glab_pager`), are
  always written to the global configuration, even without `--global`.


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

## glab config edit

<!-- help-capture: 97b6c4d83:4ed28cd77f6d -->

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

## glab config path

<!-- help-capture: 97b6c4d83:eb6c80a20046 -->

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

## glab conf

<!-- help-capture: 97b6c4d83:154cd4d70769 -->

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
  - `browser`: What browser glab should run when opening links. This global config cannot be overridden by hostname. A
  repository's local configuration cannot set it. Environment variables, first one set wins: `GLAB_BROWSER`, `BROWSER`.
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
  client_key, or a PKCS#12 bundle (.p12, .pfx) and leave client_key unset. glab dependency-firewall commands also
  present it to an https:// outbound proxy, never to package registries. Scoped per host; set it with `--host`.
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
  overridden by hostname. A repository's local configuration cannot set it. Also accepted as: `visual`, `glab_editor`.
  Environment variables, first one set wins: `GLAB_EDITOR`, `VISUAL`, `EDITOR`.
  - `git_protocol`: What protocol to use when performing Git operations. Supported values: `ssh`, `https`. Environment
  variables, first one set wins: `GLAB_GIT_PROTOCOL`, `GIT_PROTOCOL`.
  - `glab_pager`: Your desired pager command to use, such as `less -R`. Takes precedence over the PAGER environment
  variable. GLAB_PAGER takes precedence over both. A repository's local configuration cannot set it. Environment
  variable: `GLAB_PAGER`.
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
  - `minder_cli_auto_download`: Automatically download the GitLab Endpoint Agent Platform binary without prompting
  (true/false). Environment variables, first one set wins: `GLAB_MINDER_CLI_AUTO_DOWNLOAD`, `MINDER_CLI_AUTO_DOWNLOAD`.
  - `minder_cli_auto_run`: Automatically run the GitLab Endpoint Agent Platform without prompting (true/false). Set to
  true to skip the confirmation prompt. Environment variables, first one set wins: `GLAB_MINDER_CLI_AUTO_RUN`,
  `MINDER_CLI_AUTO_RUN`.
  - `no_minder_prompt`: In a project with AI Governance turned on, set to true to stop glab from prompting you to run
  `glab minder setup` after a command, and from asking coding agents to have you run setup. Answering `Never` to the
  prompt also sets it to true. Environment variable: `GLAB_NO_MINDER_PROMPT`.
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
  Not shown when standard error is not a terminal, or when `CI` or `GITLAB_CI` is true. Set `GLAB_SHOW_WHATS_NEW=false`
  to turn it off. Environment variable: `GLAB_SHOW_WHATS_NEW`.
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

## glab conf get

<!-- help-capture: 97b6c4d83:be002a13651e -->

```text

  By default, the lookup order is: environment variables, then the local repository configuration, then the global
  configuration. Use `--global` to read only from the global configuration file, or `--host` to read a per-host setting.

  Keys that glab manages for itself, and keys that name a program glab runs (`editor`, `browser`, `glab_pager`), skip
  the local repository configuration.

  If the key is not set, nothing is printed.


  USAGE

    glab config get <key> [--flags]

  EXAMPLES

    $ glab config get editor
    vim

    $ glab config get glamour_style
    notty

  FLAGS

    -g --global  Read from global config file (~/.config/glab-cli/config.yml).
    -h --help    Show help for this command.
    --host       Get per-host setting.

```

## glab conf set

<!-- help-capture: 97b6c4d83:ff719c8f2307 -->

```text

  Use `glab config set --global` to write to the global configuration.
  Specifying the `--host` flag also saves to the global configuration file.

  Keys that glab manages for itself, and keys that name a program glab runs (`editor`, `browser`, `glab_pager`), are
  always written to the global configuration, even without `--global`.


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

## glab conf edit

<!-- help-capture: 97b6c4d83:d590794691c8 -->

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

## glab conf path

<!-- help-capture: 97b6c4d83:ef30d8d642d3 -->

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

