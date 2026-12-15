---
name: glab-auth
description: Manage GitLab CLI authentication including login/logout, check auth status, switch accounts, and configure Docker registry access. Use when setting up glab for first time, troubleshooting auth issues, switching GitLab instances/accounts, or configuring Docker to pull from GitLab registry. Triggers on auth, login, logout, authentication, credentials, token, Docker registry.
---

# glab auth

## Docker helper job-token reuse (glab v1.140.0+)

For a registry mapped by global `artifact_central_domains`, the helper now reuses an eligible `ARTIFACT_CENTRAL_TOKEN` or the login cache for that registry and `CI_JOB_ID`, restricted to the `CI_SERVER_URL` instance. Attributed tokens win over unattributed ones; the environment wins ties. Cached tokens must remain valid beyond one minute. An exported token's decoded attribution is not signature verification; protect the environment and cache as credentials and trust inputs.

Without a reusable token, non-strict mode exchanges stored host credentials, ignoring ordinary `GITLAB_TOKEN`/`GITLAB_ACCESS_TOKEN` overrides; it can fall through to container-registry credentials on ordinary errors. With strict attribution, a missing attributed token, invalid strict setting or relevant configuration failure stops without that fallback. `login --docker --require-build-attribution` governs login only. Set `ARTIFACT_CENTRAL_REQUIRE_BUILD_ATTRIBUTION=true` for the whole job to enforce attribution in the separate helper on every request; accepted values are `true`, `false`, or empty/unset. Dnf still rejects required attribution.

Docker login with an ID token writes the acquired token (including permitted fallback results) to `~/.cache/glab-cli/artifact-registry-tokens`, ignoring `XDG_CACHE_HOME`: new directory 0700, temporary JSON 0600, then rename. Strict cache failure is fatal; non-strict failure warns and proceeds without guaranteed attribution. Exported-token acquisition does not populate that cache; a login without ID presentation deletes the earlier job entry, warning on failure because the helper may reuse it. Helper-install failure attempts cache cleanup but can leave Docker config/shim/global mapping writes. Explicit ID-path `--duration` must round to more than a minute; shorter than the job timeout warns. The default follows positive whole-second `CI_JOB_TIMEOUT` capped at 12 hours. Reuse does not refresh an in-flight pull/push: it can fail when its token expires.

Before login, approve the trusted helper executable/shim and PATH resolution, `${DOCKER_CONFIG:-$HOME/.docker}/config.json`, the job cache and effective glab `config.yml`. Nonempty `GLAB_CONFIG_DIR` overrides an existing legacy config and XDG locations; otherwise the existing legacy file wins, then the platform XDG user directory. Verify symlink targets, ownership and writable ancestors, including shared runner homes. Cache cleanup and restrictive creation modes are not a general no-follow trust guarantee. Keep cache/config out of job artifacts; never invoke the helper to inspect credentials. Docker receives the secret through its credential protocol (`__token__` username), not a recommended argv handoff. Do not expand tokens or proxy passwords into shell arguments; keep tracing and HTTP debug disabled.


Source (glab v1.140.0): [artifact_central.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/auth/docker/artifact_central.go), [helper.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/auth/docker/helper.go), [docker.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/artifactcentral/login/docker.go), [login.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/artifactcentral/login/login.go), [tokencache.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/api/artifactcentral/tokencache.go), [idtoken.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/api/artifactcentral/idtoken.go), [config_file.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/config/config_file.go).


## Ignored local host settings (glab v1.140.0+)

Configuration initialization now warns on stderr about nonempty local host/per-host keys and a copied `hosts:` mapping, listing sorted key names and the local file path without printing values. These settings remain ignored; the v1.139.0 host-scope rule is unchanged. The warning suggests `glab config edit --local` for removal, but performs no edit or migration. If the values were not yours, do not copy them into global config. Use a trusted environment or separate `GLAB_CONFIG_DIR` for a repository-specific identity, and inspect the effective credential/file precedence below before any approved write. The warning does not establish trust in the file, its symlinks or its ancestors.


Source (glab v1.140.0): [config_file.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/config/config_file.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/config/config.go), [config_set.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/config/set/config_set.go).


## Artifact Central Docker naming (glab v1.139.0+)

Use `glab artifact-central login --docker` for Artifact Central; the stable `glab-artifact-registry` skill covers this command and deprecated `artifact-registry` / `ar` aliases. The helper now resolves only `artifact_central_domains` from global config, not the old `artifact_registry_domains` key or environment domain variables. A legacy mapping produces a migration warning, not a credential selection. In v1.139.0, login writes a CI job-token cache without helper reuse. In v1.140.0+, the helper reuses job tokens as described above; cache creation alone still does not guarantee attribution. [v1.139.0 source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/auth/docker/artifact_central.go); [v1.139.0 source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/artifactcentral/login/docker.go).

## Host scope and effective destinations (glab v1.139.0+)

`host` and every per-host key (including token, API host, TLS, proxy, custom headers and registry domains) now skip repository-local configuration, as global-only executable and managed-state keys already do. An unscoped `config set host` or per-host key errors rather than widening a local choice. Use `host --global` for a global default and `--host <hostname>` for per-host settings; select a repository with a trusted remote or explicit `--repo`. Ignored local values are not deleted automatically. This does not make environment or global values trusted.

Before credential/config writes, resolve `glab config path` and `glab config path --dir` without displaying the file. Nonempty `GLAB_CONFIG_DIR` wins even if its file does not exist; otherwise an existing `~/.config/glab-cli/config.yml` wins, then the platform XDG user directory. Reads may fall through to system `XDG_CONFIG_DIRS`; persistence still targets the user directory from `ConfigDir()`, not a system defaults file. Global and per-host writes use that effective `config.yml`, with sibling temporary-file replacement. Local eligible settings use the Git common directory's `glab-cli/config.yml`, unless an existing legacy per-worktree file takes precedence. Inspect actual paths, symlinks, ancestors and credential consumers privately before approving access.

Environment lookup uses the **first nonempty** listed value: host `GITLAB_HOST`, `GITLAB_URI`, `GL_HOST`; access token `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN`, `OAUTH_TOKEN`; Artifact Central domain setting `GLAB_ARTIFACT_CENTRAL_DOMAINS`, `ARTIFACT_CENTRAL_DOMAINS`. Empty values do not mask later aliases. `GLAB_PROXY` overrides API proxy configuration. Environment lookup can be disabled by specific credential clients, notably Docker; do not apply generic precedence to those paths. `--global` get reads the global configuration rather than environment/local overrides. Never put token values in `config set` argv examples.

Source: [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/schema.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/config.go), [config_file.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/config_file.go), [config_set.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/config/set/config_set.go), [config_get.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/config/get/config_get.go).


Historical captured help and immutable provenance: [command reference](references/help-206ebab4f.md). Older [command captures](references/commands.md) retain their original provenance and describe earlier interfaces.

Manage GitLab CLI authentication.


## Credential-path HTTP diagnostics

With glab v1.137.0+, HTTP debug output is passed explicitly from the command factory into login, Artifact Central token exchange, apt signing-key and Docker credential-helper clients, including refresh requests. `GLAB_DEBUG_HTTP` still selects CLI stderr diagnostics; the refactor adds no stronger redaction or permission to log secrets. Keep it disabled during token issuance and protected handoffs. Existing identity precedence, verified apt key transport, credential persistence and actual apt/dnf writes versus printed recipes remain unchanged.

Source: [login.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/artifactregistry/login/login.go), [docker.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/auth/docker/docker.go), [factory.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/cmdutils/factory.go).


## Login with redirected stdin

Requires glab v1.137.0+. Login is interactive only when stdin is a terminal and prompting is enabled (including terminal output requirements). A pipe or `/dev/null` therefore disables login questions even when output remains a terminal. Supply an explicit authentication mode: `--stdin`, `--token`, `--job-token`, `--web` or `--device`; environment credentials alone do not satisfy this mode check. Prefer an approved protected token file redirected into `--stdin`; glab trims surrounding whitespace and now rejects an empty/whitespace-only token before login. Avoid `--token "$TOKEN"`: the shell expands the secret into argv before glab can handle it.

Explicit `--web`/`--device` can still start authorization with nonterminal stdin; this does not grant consent or make browser/device authorization unattended. Supply the approved hostname and needed flags rather than relying on questions. Successful login still persists credentials and selected configuration, and an explicitly requested Git credential helper changes global Git config. The existing automatic default-host rule still applies; otherwise a printed `config set --global host ...` suggestion is not an executed write. Older-compatible stdin examples below remain valid.

Source: [login.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/auth/login/login.go), [iostreams.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/iostreams/iostreams.go).


## Built-in OAuth on self-managed and Dedicated

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

Self-managed/Dedicated login uses the configured public `client_id` (including `GITLAB_CLIENT_ID`) when present, otherwise glab's built-in application ID. GitLab seeds that application from 19.7; older instances or removed/restricted applications still need an approved custom application. GitLab.com always uses the built-in ID. `glab auth login --hostname gitlab.example.com --web` therefore needs no preliminary config write on a compatible instance.

A detected built-in `invalid_client` or token-endpoint `invalid_scope` refusal can offer one interactive retry with a custom Application ID. Browser-rendered scope errors cannot always be detected; device-grant/endpoint availability has separate diagnostics. Printing registration instructions only prints a recipe and exits; it does not register an app or persist credentials. Use the public ID, never the application secret. A pasted ID is saved only after successful authorization.

Login/refresh stores `oauth2_issuing_client_id` with the OAuth credential fields so future refresh uses the issuing app even after the configured default changes. Older self-managed credentials without this field require their original configured ID or reauthentication; they never silently switch to the built-in app. Config/credential writes still need the established authorization and protected storage.

Source: [config.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/oauth2/config.go), [oauth2.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/oauth2/oauth2.go), [device.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/oauth2/device.go), [token_source.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/oauth2/token_source.go), [auth_fields.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/auth/authutils/auth_fields.go).

## OAuth client-ID preflight

Before browser OAuth login, glab checks the public client ID against the instance's token endpoint using a deliberately invalid authorization code. An HTTP 400/401 `invalid_client` rejects the ID before opening the browser. The request has a five-second timeout and does not follow redirects; network failures, other responses, or an unreadable error body let the normal login flow continue. Passing the preflight is not successful authentication. Do not manually probe token endpoints or supply application secrets to diagnose this check; login and credential storage still require the existing authorization.

## OAuth validation and recovery

GitLab.com always uses the built-in OAuth client ID; a configured `client_id` or `GITLAB_CLIENT_ID` does not override it. Self-Managed/Dedicated application IDs are trimmed and validated before opening a browser/device flow. Supply the public Application ID, not an application secret.

An `invalid_grant` during refresh first allows bounded rereads for credentials rotated by another process. If the failed refresh token is still current, glab clears it so subsequent calls do not resend it; transient failures do not clear it. Stop repeated failing operations and arrange explicitly approved reauthentication for that exact host. Do not print stored tokens or automatically broaden credential-helper scope.

For an SSH remote on a subdomain of a configured GitLab host, the diagnostic can suggest `ssh_host`. Verify those hosts represent the same instance before approving the mapping; a subdomain can be a separate instance, and glab does not silently infer trust.

## Environment credentials and trusted hosts

Environment `token`, `job_token`, and `is_oauth2` settings resolve only for trusted hosts: the effective default `host` (including `GITLAB_HOST` / `GITLAB_URI` / `GL_HOST`, or `CI_SERVER_FQDN` under CI auto-login; otherwise the configured default or `gitlab.com`), a host in the configuration's `hosts` map, or the host of a user-set `GITLAB_REPO` URL or `git@host:path` value. A bare `HOST/OWNER/REPO` value does not add trust. HTTP(S) host comparisons retain ports; SSH repository URLs use the hostname without the SSH port.

An arbitrary host supplied only through a command argument, such as a full-URL repository selector, does not receive environment credentials. glab warns when it withholds an environment token. This restriction does not remove explicit per-host stored credentials. Inspect the intended host and actor before approving authentication or changing a host selector; do not add an untrusted destination to configuration merely to suppress a warning. Non-secret environment-backed settings such as `api_host` still resolve normally, so review those routing settings too.

## Default host after login

Successful login can change the global default `host` used outside a Git repository. If the default is still `gitlab.com` and there are no credentials for it, glab selects the newly authenticated host automatically. Existing credentials, including an environment token, prevent that automatic switch; unreadable credential storage is treated conservatively. Otherwise interactive login asks first, while non-interactive login prints the `glab config set --global host <host>` command for a separate approved change. CI and a set `GITLAB_HOST`, `GITLAB_URI`, or `GL_HOST` leave the configured default unchanged. A default-host update failure is a warning after successful authentication.

Inside a checkout, remote-host selection takes precedence over the configured fallback host; an environment-selected host is authoritative and errors when no remote matches it. Verify the host after login before subsequent writes.

The Git credential helper formats its response from the resolved credential: a job token uses `gitlab-ci-token`, a personal token uses the configured host username (falling back to `glab`), and an OAuth credential uses `oauth2` plus available expiry/refresh fields. Do not infer which token was returned from a separate `job_token` config lookup. The helper remains a credential-producing command, so do not run it for diagnostics or print its output.

## Generic credential-helper protocol

`glab auth credential-helper` is a hidden, credential-producing JSON protocol, distinct from the Git credential-helper setup and `auth status`. Never invoke it as a diagnostic or capture its output: a successful response contains a token. Integrations must inspect stdout JSON `type`, not just the process status. Credential resolution errors can exit 0 with `type: "error"`; flag validation errors exit nonzero. Error `code` is stable for branching, while `message` is not. Codes are `not_authenticated`, `unsupported_auth_source`, `refresh_failed`, `keyring_unavailable`, `invalid_repo_override`, and `unknown`. An error includes `host` when resolved and `oauth_error` when the OAuth server supplies a code such as `invalid_grant`. Share only reviewed, non-secret diagnostic fields; never log the whole protocol response.

On an OAuth-only instance with personal access tokens disabled, glab can supply Git HTTP(S) credentials and refresh OAuth tokens without an OAuth client secret. GitLab.com uses the built-in client ID. With glab v1.136.0+, Self-Managed/Dedicated login also falls back to that ID when no custom public ID is configured; the instance must provide the built-in application (seeded by GitLab 19.7+). Earlier glab versions, older instances, or unavailable built-in applications need a separately approved custom application. Only when that route is required, and after approval for the exact host and persistent configuration write, run `glab config set client_id <CLIENT_ID> --host <host>` with its public Application ID, never its secret. Then, after approval for login and the host-specific global Git configuration change, run `glab auth login --hostname <host> --web --setup-git-credential-helper` (or `--device` where supported without a local browser). A built-in application refusal can offer one interactive custom-ID retry; printing registration instructions does not register an application. Older stored self-managed tokens still require their issuing client ID or approved reauthentication; a new-login fallback is not a refresh migration.

## Non-interactive Git credential helper

`glab auth login --setup-git-credential-helper` configures glab as the host-specific Git credential helper without prompting. This changes global Git configuration for that host, so obtain approval for that configuration change as well as login. It applies to HTTP(S); an SSH preference still registers an HTTPS helper. Prefer `--stdin` to putting a token in command arguments:

```bash
glab auth login --hostname gitlab.example.com --stdin --setup-git-credential-helper < token.txt
```

Keep the approved token file outside Git and out of logs. Missing keyring entries follow normal credential resolution; locked, denied, or unavailable keyring failures are surfaced. Reauthenticate for the intended host when no usable token remains; do not silently switch identities or weaken storage.

## Quick start

```bash
# Interactive login
glab auth login

# Browser/OAuth login without the prompt
glab auth login --hostname gitlab.com --web

# Check current auth status
glab auth status

# Login to different instance
glab auth login --hostname gitlab.company.com

# Logout
glab auth logout
```

## Workflows

### Machine-readable authentication status

```bash
glab auth status --hostname gitlab.example.com --output json
glab auth status --all --output json
glab auth status --all --output json --jq '.hosts[] | {host, state, user}'
```

JSON contains a `hosts` array with per-host state, user (when available), endpoint, protocol, token-source, warning, and error metadata. It never contains the token itself; `--show-token` is rejected with JSON output. Omitted optional fields should not be mistaken for empty credentials. Check both exit status and each host's state before any write, and verify the intended actor independently with `glab api user`. Keep `--jq` paired with `--output json`.

### First-time setup

1. Run `glab auth login`
2. Choose authentication method (token or browser)
3. Follow prompts for your GitLab instance
4. Verify with `glab auth status`

> `glab auth login` supports a complete setup flow:
> - `--api-host` to explicitly set a different API/Web endpoint for self-hosted instances
> - `--ssh-hostname` to explicitly set a different SSH endpoint for self-hosted instances
> - `--web` to skip the login-type prompt and go straight to browser/OAuth auth
> - `--container-registry-domains` to preconfigure registry / dependency-proxy domains during login
>
> Example: API hostname `gitlab.company.com`, SSH hostname `ssh.company.com`

For personal access tokens, glab requires at least `api` and `write_repository`. GitLab 18.9 introduced `https://<host>/-/user_settings/personal_access_tokens/legacy/new?scopes=api,write_repository`; that route does not exist on earlier releases. GitLab 18.8 and earlier use `https://<host>/-/user_settings/personal_access_tokens?scopes=api,write_repository` instead. Use the URL for the target instance rather than assuming the current GitLab.com route exists on an older self-managed server.

In non-interactive login, omitting `--hostname` resolves the target in this order: the base repository's GitLab remote, `GITLAB_HOST`, the configuration `host`, then `gitlab.com`. For credential writes, prefer an explicit `--hostname` when the surrounding repository or environment is not intentionally authoritative.

In interactive login, environment-backed configuration values pre-answer their matching setup questions only on the matching path. `GITLAB_HOST` selects the instance before remote detection. `GITLAB_API_HOST` and `GITLAB_SSH_HOST` skip the matching endpoint prompts when the hostname comes from `--hostname` or `GITLAB_HOST`; if you choose the instance-menu "GitLab Self-Managed or GitLab Dedicated instance" path, glab still prompts for endpoint hostnames unless you supply `--api-host` and `--ssh-hostname`. `GLAB_CONTAINER_REGISTRY_DOMAINS`, `GLAB_GIT_PROTOCOL`, and `GLAB_API_PROTOCOL` skip their own registry-domain and protocol prompts. Explicit command flags remain clearer for one-off credential writes and should be preferred when shell state is not tightly controlled.

For glab v1.136.0+ self-managed/Dedicated OAuth, use the built-in application when the instance provides it (GitLab 19.7+); see the compatibility and issuing-client rules above. Earlier glab versions require a configured Application ID and can guide interactive setup when it is missing. When a custom application is needed, approve registration separately in User settings > Applications or through an instance/group administrator. Printing registration instructions is not registration. A custom ID can be saved with `glab config set client_id <client_id> -g --host <hostname>` or supplied with `GITLAB_CLIENT_ID`; never supply an application secret.

### Login flag examples

Token login through `--token` or `--stdin` persists container-registry domains for the selected host too. Resolution prefers an explicit `--container-registry-domains`, then the configured value (including environment-backed configuration), then hostname-derived defaults. This preserves custom domains on re-login and makes them available to the Docker credential helper. Verify with `glab config get container_registry_domains --host <hostname>` before configuring Docker. This persistence behavior applies to the personal-token path; do not assume the separate `--job-token` path has the same setup behavior.

```bash
# Personal-token login with explicit registry domains; keep the token file outside Git
glab auth login --hostname gitlab.company.com --stdin \
  --api-protocol https --git-protocol ssh \
  --container-registry-domains "registry.gitlab.company.com,gitlab.company.com" \
  < approved-token-file
glab config get container_registry_domains --host gitlab.company.com

# Self-managed GitLab with separate API and SSH endpoints
glab auth login \
  --hostname gitlab.company.com \
  --ssh-hostname ssh.company.com

# Skip prompts and go straight to browser/OAuth auth
glab auth login --hostname gitlab.com --web

# Preconfigure multiple registry / dependency proxy domains during login
glab auth login \
  --hostname gitlab.com \
  --web \
  --container-registry-domains "registry.gitlab.com,gitlab.com"

# Supply every self-managed endpoint so only browser authorization remains interactive
glab auth login --hostname gitlab.example.com --web \
  --api-host gitlab.example.com --ssh-hostname gitlab.example.com \
  --api-protocol https --git-protocol ssh \
  --container-registry-domains registry.gitlab.example.com

# Explicitly opt out of keyring storage (stores the token as plaintext)
glab auth login --hostname gitlab.company.com --insecure-storage \
  --stdin < approved-token-file
```

### Credential storage

On a normal workstation, `glab auth login` stores credentials in the operating system keyring by default when one is available: macOS Keychain, Windows Credential Manager, or Linux Secret Service. The old `--use-keyring` flag is deprecated because keyring storage is now the default. Re-running login migrates a credential previously stored as plaintext in the config file into the keyring.

Use `--insecure-storage` only when plaintext config-file storage is explicitly required and its risk is accepted. If no keyring backend is available, glab warns and falls back to the config file. In CI (`GITLAB_CI` or `CI` is set), glab defaults to config-file storage because keyrings are usually unavailable or ephemeral; prefer environment credentials rather than persisting a login there.

If a keyring is locked, unavailable, or denies access, glab reports the credential-read failure directly. Fix keyring access or re-authenticate instead of treating the resulting error as an invalid token.

glab checks whether refreshed OAuth credentials can be saved before it refreshes the token, and serializes credential writes across concurrent `glab` processes. If multiple agents or shells share one config directory, prefer separate config directories per actor for isolation, but do not add external file locks around `glab` itself.

OAuth access tokens are refreshed with a five-minute grace period instead of waiting until they are effectively expired. If the token is still usable but refreshed credentials cannot be saved, glab keeps using the current token rather than turning the save probe into an immediate outage. For a self-managed instance under a subfolder, refresh requests use the configured subfolder; keep the exact `subfolder` host setting when diagnosing token refresh URLs.

In a sandbox such as Claude Code, `glab` must be allowed to write the directory from `glab config path --dir`, not only the `config.yml` file. `glab` writes a temporary file beside the config and then replaces the original. On snap installs, connect keyring access with `sudo snap connect glab:password-manager-service` if encrypted credential storage is required; otherwise `glab auth login` can fall back to plaintext config storage.

When re-authenticating interactively, `glab` preserves saved per-host values such as a custom API host, SSH host, and container-registry domains unless you explicitly override them with flags or prompts. Verify these values after re-authentication instead of deleting the config preemptively:

```bash
glab config get api_host --host gitlab.company.com
glab config get ssh_host --host gitlab.company.com
glab config get container_registry_domains --host gitlab.company.com
```

Non-interactive login also persists explicitly supplied `--git-protocol` and `--api-protocol` values in the host configuration. This applies to token/stdin and other prompt-free login paths, so automation can configure the protocols in the same login operation instead of requiring a later config edit. Verify the resulting host entry before relying on it:

```bash
glab auth login --hostname gitlab.company.com --stdin \
  --git-protocol ssh --api-protocol https < approved-token-file
glab config get git_protocol --host gitlab.company.com
glab config get api_protocol --host gitlab.company.com
```

Keep token files outside version control and do not print their contents.

**CI auto-login:** `GLAB_ENABLE_CI_AUTOLOGIN=true` lets glab use `CI_JOB_TOKEN` in GitLab CI/CD without a stored login. `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN`, and `OAUTH_TOKEN` still take precedence, so leave them unset when the intended credential is `CI_JOB_TOKEN`. Use explicit env tokens instead when a command needs a project, group, or personal access token.

### Agentic and multi-account setups

If you need different agents to show up as different GitLab users, use distinct GitLab bot/service accounts. Multiple PATs on one GitLab user are useful for rotation or scope separation, but they do **not** create distinct visible identities.

Use the **Actor identity** for actor-authored GitLab comments, replies, approvals, and other writes. Use an **agent identity** only when the GitLab action is explicitly that agent's own work product. Pick the intended visible actor before the first write.

A good operational pattern is one env file per actor:

```bash
# ~/.config/openclaw/env/gitlab-reviewer.env
GITLAB_TOKEN=glpat-...
GITLAB_HOST=gitlab.com
```

Keep these env files outside version control, restrict their permissions (for example `chmod 600`), be mindful of backup exposure, and prefer least-privilege bot/service-account tokens. In a reused shell, clear stale GitLab auth vars first or start a fresh shell.

If the file uses plain `KEY=value` lines, load it with exported vars before running `glab`:

```bash
unset GITLAB_TOKEN GITLAB_ACCESS_TOKEN OAUTH_TOKEN GITLAB_HOST
set -a
source ~/.config/openclaw/env/gitlab-<actor>.env
set +a
```

Why this matters:
- plain `source` does not necessarily export variables to child processes
- `glab` only sees env vars that are exported
- if `glab` cannot see the env token, it may silently fall back to shared stored auth in the active global config file
- if another env file was sourced earlier in the same shell/session, identity can be sticky in ways that are unsafe for writes unless you deliberately switch and verify

That fallback/shared-auth behavior is convenient for humans, but in multi-agent automation it can cause the wrong GitLab account to post comments, create MRs, or approve work.

### Required pre-flight before any GitLab write

Run this immediately before any GitLab write, including `glab mr note`, review submission or approval, thread replies, and any `glab api` `POST`/`PATCH`/`PUT`/`DELETE` call:

```bash
glab auth status --hostname "$GITLAB_HOST"
glab api --hostname "$GITLAB_HOST" user
```

This assumes the target actor env file set `GITLAB_HOST` for the exact GitLab instance you intend to modify. Do not write until both commands clearly show the intended visible actor on that host.

### Wrong-identity remediation

If a comment or reply was posted under the wrong identity:

1. Stop posting.
2. Delete the mistaken comment or reply if cleanup is needed.
3. `unset GITLAB_TOKEN GITLAB_ACCESS_TOKEN OAUTH_TOKEN GITLAB_HOST` or start a fresh shell.
4. Source the correct env file with `set -a; source ...; set +a`.
5. Rerun `glab auth status --hostname "$GITLAB_HOST"` and `glab api --hostname "$GITLAB_HOST" user`.
6. Repost under the correct actor.
7. Verify the thread no longer shows the wrong visible author for the replacement message.

If the wrong-identity write changed state beyond a comment or reply, re-auth as above and then use the matching GitLab reversal for that write under the correct actor and host, such as unapproving an MR or issuing the compensating `glab api --hostname "$GITLAB_HOST"` mutation for the exact resource that was changed.

### Switching accounts/instances

1. **Logout from current:**
   ```bash
   glab auth logout
   ```

2. **Login to new instance:**
   ```bash
   glab auth login --hostname gitlab.company.com
   ```

3. **Verify:**
   ```bash
   glab auth status --hostname gitlab.company.com
   ```

### Docker registry access

1. **Configure Docker helper:**
   ```bash
   glab auth configure-docker
   ```

2. **Verify Docker can authenticate:**
   ```bash
   docker login registry.gitlab.com
   ```

3. **Pull private images:**
   ```bash
   docker pull registry.gitlab.com/group/project/image:tag
   ```

`configure-docker` adds glab only for the configured GitLab registry domains.
It preserves unrelated Docker credential helpers and refuses to replace a
different helper already assigned to the same domain. If a domain has legacy
credentials from `docker login`, glab warns that the helper takes precedence;
after verifying helper-based access, use the exact suggested `docker logout
<domain>` command to remove the shadowed entry. For a helper conflict, use the
[status-only diagnostic below](#docker-helper-diagnostic) for that registry.
The file is `${DOCKER_CONFIG:-$HOME/.docker}/config.json`; confirm the destination
privately with the operator. Keep any backup private and outside the repository.
Do not display the file or raw helper values in agent output, logs, or chat.
Keep the current helper until the operator explicitly approves a migration.

glab normally installs the helper script beside the glab binary. If that directory is not writable, it falls back to `~/.local/bin`, then another writable directory already on `PATH`; if the chosen directory is not on `PATH`, follow the reported path instruction before testing Docker. Do not make the glab installation directory broadly writable just to place the helper there.

## Troubleshooting

**"401 Unauthorized" errors:**
- Check status: `glab auth status`
- Verify token hasn't expired (check GitLab settings)
- Re-authenticate: `glab auth login`

**Re-login still looks stuck after changing auth method:**
- If you switched from browser/OAuth login to token-based login and `glab` still appears to use stale stored credentials, run `glab auth login` again instead of assuming the config must be edited manually.
- After re-login, verify with `glab auth status` before retrying the failing command.

**Env-token auth failures:**
- If `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN`, or `OAUTH_TOKEN` is exported, it overrides stored credentials only for trusted hosts (see above).
- `GITLAB_TOKEN` and `GITLAB_ACCESS_TOKEN` are treated as personal access tokens independently of a stored OAuth profile, so a temporary PAT does not inherit or refresh saved OAuth state.
- If the host is configured for OAuth but an environment variable contains an OAuth access token, set `GLAB_IS_OAUTH2=true`; otherwise glab sends the environment token as a personal access token. `glab auth status` reports this scheme mismatch after a 401.
- If auth suddenly fails, check whether an env token is being picked up before assuming your saved login is broken. `glab auth login` and `glab auth status` warn when this precedence applies.
- Run `type glab` to distinguish a wrapper that intentionally injects a token (for example, a 1Password shell plugin alias) from a plain executable path. A wrapper can be expected and need no action; a plain path means the token came from the shell profile, current environment, or CI variables.
- These failures can affect both read operations and writes, not just write pre-flight checks.
- Verify the active actor and token path with `glab auth status` and `glab api user` before any GitLab write.
- In multi-agent shells, deliberately re-source the intended env file with `set -a; source ...; set +a` before retrying.

**Self-managed OAuth URL or refresh problems:**
- Re-authenticate with the full configured host/subfolder; browser OAuth includes the configured subfolder in its authorization URL.
- OAuth token refresh also uses the configured subfolder; verify `glab config get subfolder --host <host>` before assuming the token endpoint is at the host root.
- A stored OAuth token inside the five-minute expiry grace period is proactively refreshed when credentials can be saved.
- A re-authentication response that omits a replacement refresh token preserves the existing refresh token instead of clearing it.
- If refresh fails with `invalid_grant`, re-run `glab auth login`; a revoked/expired OAuth grant or an earlier failed credential save can leave stored OAuth credentials stale.
- If OAuth refresh fails inside a sandbox with a credential-save error, grant write access to `glab config path --dir` and re-authenticate. Retrying the same stale token normally will not repair the saved credential.
- Docker and other helpers skip OAuth refresh for hosts authenticated with personal access tokens; check the token type before debugging OAuth state.

**Multiple instances:**
- Use `--hostname` flag to specify instance
- Each instance maintains separate auth

<a id="docker-helper-diagnostic"></a>

**Docker authentication fails:**
- Re-run: `glab auth configure-docker`
- Check only the intended registry's helper with the read-only diagnostic below
  (requires Python 3 and a Bash-compatible shell). Replace `registry.gitlab.com`
  with one non-empty exact registry key.
  It respects `DOCKER_CONFIG`, falling back to `$HOME/.docker` when unset or empty.
  Never print the full config: it can contain credentials for unrelated registries.
- If Python 3 or a compatible shell is unavailable (including PowerShell/cmd-only
  hosts), stop this optional diagnostic. Do not fall back to displaying the file,
  a raw selected value, or credential-helper output. Ask the operator to inspect
  the selected registry privately and report only `glab-cli`, `glab`,
  `not configured`, or `different helper configured`. Do not install tools or
  change configuration merely to run this check without operator approval.

```bash
python3 - registry.gitlab.com <<'PY'
import json
import os
import sys
from pathlib import Path

if len(sys.argv) != 2 or not sys.argv[1]:
    sys.exit("Usage: pass one registry key.")

config_dir = os.environ.get("DOCKER_CONFIG") or str(Path.home() / ".docker")
try:
    with (Path(config_dir) / "config.json").open(encoding="utf-8") as config_file:
        contents = config_file.read()
        config = json.loads(contents) if contents.strip(" \t\r\n") else {}
    if not isinstance(config, dict):
        raise ValueError
    helpers = config.get("credHelpers")
    if helpers is None:
        helpers = {}
    if not isinstance(helpers, dict):
        raise ValueError
    helper = helpers.get(sys.argv[1], "")
    if helper is None:
        helper = ""
    if not isinstance(helper, str):
        raise ValueError
except FileNotFoundError:
    sys.exit("Docker config is missing.")
except (OSError, ValueError, RecursionError):
    # Do not include exception details: they can contain config data or paths.
    sys.exit("Docker config is unreadable or invalid.")
if helper == "glab-cli":
    print("Selected registry credential helper: glab-cli")
elif helper == "glab":
    print("Selected registry credential helper: glab")
elif not helper:
    print("Selected registry credential helper: not configured")
else:
    print("Selected registry credential helper: different helper configured")
PY
```

The diagnostic reports fixed statuses for `glab-cli` (auth configure-docker),
`glab` (Artifact Central), another helper, or no per-registry helper. It never
invokes a credential helper or prints raw configuration values, even values
containing only letters, digits, or punctuation. A different helper is not
permission to replace it: keep it and ask the operator to review the conflict
privately before approving migration. Artifact Central's `glab` helper is a
separate integration; see `glab-artifact-registry`.
Empty or JSON-whitespace-only files, null `credHelpers` maps, and null/empty
selected helpers report `not configured`. Missing/unreadable files, invalid
shapes, and malformed JSON produce a fixed error and exit 1. The diagnostic
deliberately rejects trailing data and non-object roots even where Docker's
loader tolerates them; this is a conservative inspection boundary, not a claim
that Docker cannot load the file. Stop and ask for private operator review on
error, rather than automatically repairing it. Missing, empty, or extra registry
arguments produce a fixed usage error before any config read.
A successful check exits 0 even when the helper is absent or different; this is
configuration inspection, not an authentication test. Global credential stores
and legacy `auths` entries are deliberately not reported.

## Subcommands

See [historical captured help](references/help-206ebab4f.md) for detailed flag documentation:
- `login` - Authenticate with GitLab instance
- `logout` - Log out of GitLab instance
- `status` - View authentication status
- `configure-docker` - Configure Docker to use GitLab registry
- `docker-helper` - Docker credential helper
- `dpop-gen` - Generate DPoP token

## Related Skills

**Initial setup:**
- After authentication, see `glab-config` to set CLI defaults
- See `glab-ssh-key` for SSH key management
- See `glab-gpg-key` for commit signing setup

**Repository operations:**
- See `glab-repo` for cloning repositories
- Authentication required before first clone/push
