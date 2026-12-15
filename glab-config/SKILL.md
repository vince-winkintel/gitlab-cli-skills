---
name: glab-config
description: Manage glab CLI configuration settings including defaults, preferences, and per-host settings. Use when configuring glab behavior, setting defaults, or viewing current configuration. Triggers on config, configuration, settings, glab settings, set default.
---

# glab config

## Ignored local host settings (glab v1.140.0+)

Configuration initialization now warns on stderr about nonempty local host/per-host keys and a copied `hosts:` mapping, listing sorted key names and the local file path without printing values. These settings remain ignored; the v1.139.0 host-scope rule is unchanged. The warning suggests `glab config edit --local` for removal, but performs no edit or migration. If the values were not yours, do not copy them into global config. Use a trusted environment or separate `GLAB_CONFIG_DIR` for a repository-specific identity, and inspect the effective credential/file precedence below before any approved write. The warning does not establish trust in the file, its symlinks or its ancestors.


Source (glab v1.140.0): [config_file.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/config/config_file.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/config/config.go), [config_set.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/config/set/config_set.go).


## Host scope and effective destinations (glab v1.139.0+)

`host` and every per-host key (including token, API host, TLS, proxy, custom headers and registry domains) now skip repository-local configuration, as global-only executable and managed-state keys already do. An unscoped `config set host` or per-host key errors rather than widening a local choice. Use `host --global` for a global default and `--host <hostname>` for per-host settings; select a repository with a trusted remote or explicit `--repo`. Ignored local values are not deleted automatically. This does not make environment or global values trusted.

Before credential/config writes, resolve `glab config path` and `glab config path --dir` without displaying the file. Nonempty `GLAB_CONFIG_DIR` wins even if its file does not exist; otherwise an existing `~/.config/glab-cli/config.yml` wins, then the platform XDG user directory. Reads may fall through to system `XDG_CONFIG_DIRS`; persistence still targets the user directory from `ConfigDir()`, not a system defaults file. Global and per-host writes use that effective `config.yml`, with sibling temporary-file replacement. Local eligible settings use the Git common directory's `glab-cli/config.yml`, unless an existing legacy per-worktree file takes precedence. Inspect actual paths, symlinks, ancestors and credential consumers privately before approving access.

Environment lookup uses the **first nonempty** listed value: host `GITLAB_HOST`, `GITLAB_URI`, `GL_HOST`; access token `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN`, `OAUTH_TOKEN`. For `artifact_central_domains` (v1.139.0+), check `GLAB_ARTIFACT_CENTRAL_DOMAINS` then `ARTIFACT_CENTRAL_DOMAINS`. Through v1.138.0, `artifact_registry_domains` instead uses `GLAB_ARTIFACT_REGISTRY_DOMAINS` then `ARTIFACT_REGISTRY_DOMAINS`. The old names are not aliases in v1.139.0; the Docker helper reads domain mappings from the global file, not these variables. Empty values do not mask later aliases. `GLAB_PROXY` overrides API proxy configuration. Environment lookup can be disabled by specific credential clients, notably Docker; do not apply generic precedence to those paths. `--global` get reads the global configuration rather than environment/local overrides. Never put token values in `config set` argv examples.

Source: [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/schema.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/config.go), [config_file.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/config_file.go), [config_set.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/config/set/config_set.go), [config_get.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/config/get/config_get.go).


Historical complete help: [v1.135.0 parent, subcommand and alias captures](references/help-97b6c4d83.md). Historical captures below retain their original provenance.


## Unified global-only program settings

The v1.137.0 source folds the internal `RunsProgram` classification into `GlobalOnly`. It preserves the v1.133.0+ restriction: repository-local `editor` (including aliases), `browser`, `glab_pager` and managed binary paths cannot select executables; reads skip local values and `config set` routes these settings to global configuration. This refactor does not raise that compatibility minimum or make environment/global executable values trusted.

Inside a repository, an implicit global write now uses the common “always stored in the global configuration” notice. Outside a repository there is no routing warning; an absent warning does not mean a local write. Host-scoped/explicit-global validation, environment fallback, existing managed-state keys and approval for persistent executable selections remain unchanged.

Source: [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/config/schema.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/config/config.go), [config_set.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/config/set/config_set.go).


## OAuth issuing-client metadata

With glab v1.136.0+, `client_id` is optional for self-managed/Dedicated instances providing glab's built-in OAuth application (seeded by GitLab 19.7+). Custom public IDs still override it there. Hidden `oauth2_issuing_client_id` is CLI-managed per-host string state, not a user-settable option: login/refresh tracks the issuing app to keep refresh compatible. Do not manually rewrite it or clear credentials to change application selection. See the auth skill for older-token migration and fallback.

Source: [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/config/schema.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/oauth2/config.go).


## Minder setup-offer configuration

With glab v1.135.0+, `no_minder_prompt` (default false) and hidden `minder_prompt_snoozed_at` live in global configuration: local values are ignored and unscoped `config set` routes writes globally. `GLAB_NO_MINDER_PROMPT` controls the opt-out; the snooze stores an RFC3339 timestamp for seven days. Answering `Never` persists global `no_minder_prompt=true`; `Not now`, an interrupted prompt, or `glab minder setup --uninstall` snoozes the offer for seven days. If saving `Never` fails, glab reports the failure and the seven-day snooze remains. This controls setup offers, not consent for managed binaries or transcript uploads. Detected agents must still refer setup to the human.

Use schema names rather than deriving keys from command names: legacy `govern` does not imply accepted `govern_cli_*` keys, and `no_minder_prompt` is separate from `no_prompt`. Unknown keys are rejected by `config set`; hidden state keys need not appear in help. Environment aliases and runtime parsing can differ, as documented below; do not infer `GLAB_` names for every key or assume a schema-listed variable controls every caller.

Source: [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/config/schema.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/config/config.go), [config_set.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/config/set/config_set.go), [setupprompt.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/govern/setupprompt/setupprompt.go).

## Default group scope

Verified against glab v1.134.0 source; this clarification does not raise the commands' earlier compatibility minima. This is a source-backed summary, not a new binary help capture. Historical help retains its original version and normalization.

`GITLAB_GROUP` is a default for supported operations including MR/issue/variable lists and deploy-token get/list. An explicit `--group` or `--repo` takes precedence. It does not select a hostname; verify the effective GitLab host and scope before authenticated operations.

Source: [envvars.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/config/envvars.go).

## Repository resolution and Minder settings

Requires glab v1.132.0 or later for the behavior in this section. This is a source-backed summary; retained help captures keep their original immutable version and are not v1.132.0 binary verification.

If `git rev-parse --git-dir` fails, glab skips repository-local config instead of guessing `.git/glab-cli/config.yml`; local editing/writing fails as “not a Git repository.” Valid worktrees retain shared-config and legacy per-worktree precedence.

Self-managed `www.` hostnames remain distinct and are preserved, including ports. Only `www.gitlab.com` (optionally with a port) is normalized to `gitlab.com`; confirm the actual host before authentication or a write.

Global `minder_cli_auto_run` and `minder_cli_auto_download` have `GLAB_MINDER_CLI_*` environment equivalents (also the unprefixed `MINDER_CLI_*` forms). Do not enable them as part of diagnostics. `GLAB_MINDER_CLI_BINARY_PATH`/`minder_cli_binary_path` selects a custom executable and bypasses managed download/version/update checks; that requires separate executable provenance and authorization. `GITLAB_ORGANIZATION_ID` is an environment-only routing header, not a configuration key.

Source: [local_config.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/config/local_config.go), [config_edit.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/commands/config/edit/config_edit.go), [repo.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/glrepo/repo.go), [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/config/schema.go).

## Shared local configuration and client certificates

Repository-local config lives in the Git common directory (`glab-cli/config.yml`) and is shared across linked worktrees unless that worktree already has its own legacy `glab-cli/config.yml`, which keeps precedence. Approve the repository-wide effect of local changes; stack selection remains worktree-local. `GLAB_PROXY` overrides the per-host API `proxy` key; it is distinct from package-manager registry proxies.

`client_cert` accepts a PEM/DER certificate with `client_key`, or a PKCS#12 bundle with no `client_key`. `client_key` accepts PEM/DER PKCS#8, PKCS#1, or EC keys. `client_cert_password` / `GLAB_CLIENT_CERT_PASSWORD` decrypts a PKCS#12 bundle and is keyring-backed when `use_keyring` is true. Use protected certificate/key paths and an already securely provisioned password environment, never password values in `config set` argv or diagnostic output.

## Host selection and output rendering

The configured `host` key is a fallback, not a constraint on repository remotes. Inside a repository, a remote on another host can select that host. Environment host selectors (`GITLAB_HOST`, `GITLAB_URI`, `GL_HOST`, or the corresponding CI auto-login source) remain authoritative; no matching remote produces an error rather than silently switching hosts. Explicit full-URL repository selectors carry their own host. This host-selection rule is separate from normal setting precedence: environment values, non-empty per-host settings/eligible keyring credentials, local config, global config, then defaults. With v1.139.0+, host and per-host keys also skip local config (see the host-scope section above). Managed state skips local config; with glab v1.133.0+, so do `editor`, `browser`, and `glab_pager`, including their aliases. See [program selection](#programs-selected-by-configuration) and the [runtime environment exceptions](#non-interactive-prompts-and-config-validation).

Environment credential precedence applies only to trusted hosts; a host supplied solely in a command argument receives no environment token. See [glab-auth](../glab-auth/SKILL.md#environment-credentials-and-trusted-hosts) for default-host, configured-host, `GITLAB_REPO`, port, and CI rules. Host selection and credential eligibility are separate checks.

Global output color is controlled by `GLAB_COLOR=auto|never|always` or the global `color` config key. `always`/`never` override `NO_COLOR`; `auto` detects terminal output and honors legacy color environment behavior. There is no global `--color` CLI flag. `glab mr diff --color` is a separate command-specific option; label color flags set label metadata. For credential-free, uncolored help use `GLAB_COLOR=never glab help <command>`.

`glamour_style` defaults to `auto` and detects the terminal background; explicit `dark`, `light`, `notty`, and custom styles remain available. Existing seeded `dark` defaults can migrate once to `auto`; use an explicit environment style override when deterministic rendering matters. Help retains Fang's indented uppercase headings and can wrap or truncate examples. Preserve exact help output when capturing references, and use supported JSON output rather than parsing terminal formatting. Error text is displayed as written, so punctuation is not a stable parsing contract. Terminal Markdown preserves explicit hard line breaks (two trailing spaces or a backslash before a newline); soft line breaks still follow normal Markdown rendering. This affects display, not stored GitLab text or JSON payloads.

## Overview

Authored synopsis (not a binary capture). The complete historical help, including
per-key environment aliases, scope, and warnings, is in
[references/commands.md](references/commands.md#config). It shows the pre-v1.139.0
registry key; use the version-specific names below.

- Global behavior: `branch_prefix`, `browser`, `check_update`, `color`, `debug`,
  `display_hyperlinks`, `duo_cli_auto_download`, `duo_cli_auto_run`, `editor`,
  `git_protocol`, `glab_pager`, `glamour_style`, `host`, `no_prompt`,
  `no_minder_prompt` (glab v1.135.0+), `notify_skill_updates`, `orbit_cli_auto_download`, `orbit_cli_auto_run`,
  `minder_cli_auto_download`, `minder_cli_auto_run` (the Minder pair requires glab v1.132.0 or later),
  `remote_alias`, `show_whats_new`, and `telemetry`.
- Per-host behavior: `api_host`, `api_protocol`, `artifact_central_domains`
  (v1.139.0+; `artifact_registry_domains` through v1.138.0),
  `ca_cert`, `client_cert`, `client_cert_password`, `client_id`, `client_key`, `container_registry_domains`,
  `custom_headers`, `job_token`, `proxy`, `skip_tls_verify`, `ssh_host`, `subfolder`,
  `token`, and `use_keyring`. Select these with `--host <hostname>`.
- Use canonical keys in new automation. Accepted compatibility aliases and their
  environment-variable precedence are documented below and in the full reference.

```text
glab config [command] [--flags]

Commands:
  edit             Open the configuration file
  get <key>        Print a configuration value
  path             Print the global configuration file location
  set <key> <value>  Update a configuration value

Flags:
  -g, --global     Use global configuration
  -h, --help       Show help
```

## Quick start

```bash
glab config --help
```

## Per-host proxy configuration

Configure `proxy` for each GitLab host that requires a fixed proxy. This is useful when different GitLab instances (for example gitlab.com versus a self-hosted instance) require different proxy settings.

```bash
# Set the proxy for a specific host
glab config set proxy "http://proxy.example.com:8080" --host gitlab.mycompany.com

# Verify
glab config get proxy --host gitlab.mycompany.com
```

**Precedence:** A nonempty `GLAB_PROXY` is checked first, then the stored per-host `proxy`. If neither selects a proxy, glab falls back to Go's standard `HTTP_PROXY`, `HTTPS_PROXY`, and `NO_PROXY` handling. The stored `proxy` is host-scoped; use `--host` rather than writing a top-level value with `--global`. Confirm the environment override as well as the stored host setting when verifying the route.

## Dynamic custom headers for authenticating proxies

For an authenticating proxy or access gateway, add a `custom_headers` list under the exact host entry in the global config. Each item must contain `name` and exactly one source: literal `value`, `valueFromEnv`, or `valueFromCommand`. Prefer `valueFromEnv` or a credential helper command so secrets are not stored directly in YAML.

```yaml
hosts:
  gitlab.example.com:
    custom_headers:
      - name: X-Proxy-Client-ID
        value: public-client-id
      - name: X-Proxy-Client-Secret
        valueFromEnv: PROXY_CLIENT_SECRET
      - name: Proxy-Authorization
        valueFromCommand: proxy-token-helper
```

Use `glab config edit --global` to edit the structured list; do not force it through a scalar `config set` call. A command source is split into an executable and arguments without an implicit shell, runs once per `glab` process with a 30-second timeout, and must print one non-empty line without NUL bytes. Its trimmed result is reused for all requests in that process, including OAuth refresh. If shell expansion is unavoidable, invoke a reviewed shell explicitly; otherwise prefer `valueFromEnv`.

Treat custom header values as credentials. Keep literal secrets out of config, logs, command arguments, and repositories. Verify the host before enabling a header because `glab` attaches configured headers to requests for that host.

## Configuration file search order

glab uses this global config selection:

1. `$GLAB_CONFIG_DIR/config.yml` when `GLAB_CONFIG_DIR` is set. This is an explicit override; glab uses this directory even when no config file exists there yet.
2. Otherwise, the first existing normal candidate wins:
   - `~/.config/glab-cli/config.yml`, retained as the legacy location.
   - `$XDG_CONFIG_HOME/glab-cli/config.yml` (on macOS this defaults to `~/Library/Application Support/glab-cli/config.yml`).
   - `$XDG_CONFIG_DIRS/glab-cli/config.yml` for system-wide defaults. The usual Linux default is `/etc/xdg/glab-cli/config.yml`; on macOS, set `XDG_CONFIG_DIRS` explicitly when relying on system-wide config.

Files are not merged. If both the legacy and platform-specific XDG files exist, glab uses the legacy file and warns. Repository-local settings live at `glab-cli/config.yml` under the Git common directory (`git rev-parse --git-common-dir`), shared across linked worktrees. An existing legacy file under the worktree-specific Git directory (`git rev-parse --git-dir`) takes precedence for that worktree. Approve the shared effect before changing local settings. Per-host settings are stored in the selected global file. Prefer `glab config get`, `set`, and `edit` over directly modifying files, and do not copy stored tokens into logs or version control.

## glab-managed global state

State that glab maintains for itself stays in the global config: update-check timestamps, `last_seen_version`, `last_whatsnew_version`, and Duo/Orbit managed-binary version, path, checksum, and update timestamps. Stale copies in repository-local config are ignored on reads. For these keys, an unscoped `config set` writes to the global file even without `--global` and reports that routing. With glab v1.133.0+, the user settings `editor`, `browser`, and `glab_pager` (including aliases) also skip local reads and route writes to the global file; see [program selection](#programs-selected-by-configuration). Other ordinary user settings retain their existing local/global behavior. This does not make every config key global-only or move OAuth/token handling into this category. Do not edit managed state to suppress diagnostics or trigger downloads; inspect the relevant help and approve any configuration change separately.

## Locate the active global config

Use `glab config path` instead of hard-coding the global config file location. It prints the path even when the file does not exist yet; `--dir` prints the parent directory.

```bash
glab config path
glab config path --dir
$EDITOR "$(glab config path)"
```

When a sandboxed tool needs permission to let `glab` refresh or rewrite credentials, grant write access to the directory from `glab config path --dir`, not just the `config.yml` file. `glab` writes a temporary file in that directory and then replaces the config file.

## Env-first agent pattern

For agentic setups, prefer per-agent env files over one shared shell profile. Example:

```bash
# ~/.config/openclaw/env/gitlab-reviewer.env
GITLAB_TOKEN=glpat-...
GITLAB_HOST=gitlab.com
```

Keep these env files outside version control, restrict their permissions (for example `chmod 600`), be mindful of backup exposure, and use least-privilege bot/service-account tokens.

Load plain `KEY=value` env files with exported variables so `glab` sees them. The exact clear-and-load commands are in [`glab-auth` → Agentic and multi-account setups](../glab-auth/SKILL.md#agentic-and-multi-account-setups).

A plain `source` of the env file updates the current shell but may leave the values unexported. In that case `glab` can miss the env overrides and silently reuse stored auth from the active global config file.

Use distinct GitLab bot/service accounts when agents need distinct visible identities. Multiple PATs on one GitLab user still act as that same user.

## Non-interactive prompts and config validation

Use `GLAB_NO_PROMPT=1` for non-interactive automation that must fail instead of prompting, and unset inherited `NO_PROMPT` for that invocation: the deprecated variable is checked first, even when empty or false. Upstream docs now prefer the `GLAB_`-prefixed name; older `NO_PROMPT` should not be used in new scripts.

```bash
env -u NO_PROMPT GLAB_NO_PROMPT=1 glab repo prune --dry-run
```

For keys resolved through the config lookup, such as `editor`, `browser`, `remote_alias`, and `glamour_style`, the first nonempty environment variable wins in schema order, shown per key by `glab config --help` or the [configuration documentation’s environment-variable section](https://docs.gitlab.com/cli/configuration/#environment-variables). Prefer the `GLAB_`-prefixed names in new automation when one exists; only aliases listed for the installed version are fallbacks in that lookup. Runtime initialization can take a different path; the schema list alone is not a universal runtime precedence rule.

Representative schema-order examples:

- `remote_alias`: `GLAB_REMOTE_ALIAS`, `GIT_REMOTE_URL_VAR`, `GIT_REMOTE_ALIAS`, `REMOTE_ALIAS`, `REMOTE_NICKNAME`, `GIT_REMOTE_NICKNAME`
- `editor`: `GLAB_EDITOR`, `VISUAL`, `EDITOR`
- `check_update`: `GLAB_CHECK_UPDATE`, `CHECK_UPDATE` (runtime exception below)
- `glamour_style`: `GLAB_GLAMOUR_STYLE`, `GLAMOUR_STYLE`
- `no_prompt`: `GLAB_NO_PROMPT`, `NO_PROMPT`, `PROMPT_DISABLED` (runtime exception below)
- `api_protocol`: `GLAB_API_PROTOCOL`, `API_PROTOCOL`
- `artifact_registry_domains`: `GLAB_ARTIFACT_REGISTRY_DOMAINS`, `ARTIFACT_REGISTRY_DOMAINS` (through v1.138.0). [v1.138.0 source](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/config/schema.go).
- `artifact_central_domains`: `GLAB_ARTIFACT_CENTRAL_DOMAINS`, `ARTIFACT_CENTRAL_DOMAINS` (v1.139.0+; Docker helper reads the global file, not environment domain overrides). [v1.139.0 source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/schema.go).
- `container_registry_domains`: `GLAB_CONTAINER_REGISTRY_DOMAINS`, `CONTAINER_REGISTRY_DOMAINS`
- `duo_cli_auto_download` and `duo_cli_auto_run`: `GLAB_DUO_CLI_AUTO_DOWNLOAD` / `DUO_CLI_AUTO_DOWNLOAD`, `GLAB_DUO_CLI_AUTO_RUN` / `DUO_CLI_AUTO_RUN`
- `orbit_cli_auto_download` and `orbit_cli_auto_run`: `GLAB_ORBIT_CLI_AUTO_DOWNLOAD` / `ORBIT_CLI_AUTO_DOWNLOAD`, `GLAB_ORBIT_CLI_AUTO_RUN` / `ORBIT_CLI_AUTO_RUN`
- `minder_cli_auto_download` and `minder_cli_auto_run` (glab v1.132.0 or later): `GLAB_MINDER_CLI_AUTO_DOWNLOAD` / `MINDER_CLI_AUTO_DOWNLOAD`, `GLAB_MINDER_CLI_AUTO_RUN` / `MINDER_CLI_AUTO_RUN`; enabling these still requires separate download/execution approval.
- `proxy`: `GLAB_PROXY` only; there is no `PROXY` compatibility fallback. A nonempty `GLAB_PROXY` takes precedence over the stored per-host `proxy`; if neither selects a proxy, standard protocol-specific proxy handling applies. Confirm the intended route rather than assuming a generic `PROXY` variable is honored.
- `skip_tls_verify` and `use_keyring`: `GLAB_SKIP_TLS_VERIFY` / `SKIP_TLS_VERIFY`, `GLAB_USE_KEYRING` / `USE_KEYRING`

Runtime exceptions:

- Prompt initialization checks `NO_PROMPT` first, then `GLAB_NO_PROMPT`, then config lookup for `no_prompt`. Either environment variable, when set, decides immediately: `0`/`false` leaves prompts enabled; an empty or invalid boolean warns and also yields false. A set `NO_PROMPT` therefore overrides even `GLAB_NO_PROMPT=1`.
- Update checks first parse a set `GLAB_CHECK_UPDATE`, including empty/invalid values (warning and false), before consulting config lookup for `check_update`. Empty does not fall through to `CHECK_UPDATE` or stored config on this runtime path.
- Pager initialization distinguishes a set-but-empty `GLAB_PAGER` from an unset variable; see [program selection](#programs-selected-by-configuration).

Source: [runtime initialization and update checks](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/cmd/glab/main.go), [boolean environment parsing](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/utils/utils.go), and [config environment lookup](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/config/config.go).

Existing GitLab-specific names such as `GITLAB_HOST`, `GITLAB_API_HOST`, `GITLAB_CLIENT_ID`, `GITLAB_SSH_HOST`, `GITLAB_SUBFOLDER`, and token variables retain their documented names. Do not rename secrets or host selectors speculatively.

`glab config set` validates keys against the canonical config schema. If a set operation fails, check the spelling and whether the setting is host-scoped (`--host`) or global (`--global`) rather than forcing an unknown key into the config file.

Registered aliases are accepted case-insensitively and persist under their canonical key. For example, `glab config set visual nano --global` updates `editor`; both `glab config get visual --global` and `glab config get editor --global` then resolve the same value. Prefer canonical names in new automation even though aliases remain supported.

`glab_pager` and `debug` are valid global settings. `GLAB_PAGER` takes precedence over `glab_pager`, which takes precedence over `PAGER`; `GLAB_DEBUG` can override the persisted debug setting.

## Programs selected by configuration

With glab v1.133.0+, repository-local configuration cannot choose `editor`, `browser`, or `glab_pager`. Their canonical keys and registered aliases skip local values; `config set` routes these keys to the global file even without `--global` and reports that routing. Use explicit `--global` when making an approved change. Ordinary repository settings such as `git_protocol` still use local overrides; this is not a blanket restriction on local configuration.

Environment selection remains active and skips empty values: editor uses `GLAB_EDITOR`, `VISUAL`, then `EDITOR`; browser uses `GLAB_BROWSER`, then `BROWSER`. The pager is initialized from `GLAB_PAGER` (when set) or `PAGER`, then a nonempty effective `glab_pager` config value replaces it; the config lookup itself honors `GLAB_PAGER` first. An empty `GLAB_PAGER` suppresses the initial `PAGER` fallback, but a nonempty stored `glab_pager` still replaces it because config lookup ignores empty environment values. These settings still select executable programs from the user's environment/global configuration; this change does not make untrusted environment values safe or replace execution approval.

Source: [config lookup](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/config/config.go), [key schema](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/config/schema.go), [global write routing](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/commands/config/set/config_set.go), [pager initialization](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/cmd/glab/main.go) and [environment fallback](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/iostreams/pager.go). Historical captured help retains its original provenance and may describe the older local lookup order.

## Shell completion

With shell integration installed, `config get` suggests visible canonical keys plus registered aliases; `config set` suggests visible user-settable canonical keys. Value completion resolves aliases, offers boolean/enum values, filters certificate paths to pem/crt/cer/cert and private-key paths to pem/key, and allows file completion for `glamour_style`. It does not complete stored secret values. Completion is not approval to read credential-bearing keys or write configuration; use non-secret keys for diagnosis and never print a token with `config get`.

## Common Settings

```bash
# Read one non-secret global setting
glab config get editor --global

# Set default editor
glab config set editor vim --global

# Set pager
glab config set glab_pager "less -R" --global

# Enable detailed glab/Git/DNS diagnostics
glab config set debug true --global

# Disable update checks
glab config set check_update false --global

# Select the Git remote glab should prefer
glab config set remote_alias origin --global

# Allow Duo CLI to download and run without wrapper prompts
glab config set duo_cli_auto_download true --global
glab config set duo_cli_auto_run true --global

# Set default host
glab config set host https://gitlab.mycompany.com --global
```

## Subcommands

See [references/commands.md](references/commands.md) for full `--help` output.
