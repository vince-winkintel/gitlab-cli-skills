# glab auth subcommands

Retained binary help fences are historical, unchanged, and retain their original provenance. New v1.140.0 behavior below is source-backed authored guidance, not a new capture.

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

The retained help fences below are historical and unchanged; v1.139.0 behavior is described in authored source-backed sections.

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


> **Help provenance.** An adjacent `help-capture` marker selects only its matching key below; an explicit per-block capture label applies only when no marker is present. Historical unmarked notes never override either selector. Keyed captures use checksum-verified official macOS arm64 glab binaries. Complete renderer output is preserved except trailing spaces/tabs: indentation, blank lines, heading/flag casing, product spelling (including `Gitlab`), examples, wrapping, and truncation are unchanged. Unmarked legacy captures retain the scoped normalization and older-version guidance stated below.
>
> - `2e352a17e`: source commit `2e352a17e7e00bef420b0f38e0ce9ab4e1a38e5d`; archive SHA-256 `017b14c9bb8d54ba1ea2007607f86dbde0352ad8dea566e2647e9c1bae86bcac`.
> - `4dd0d32d1`: source commit `4dd0d32d18361db6c1c668eb4ac691c0d6edf255`; archive SHA-256 `11980310aaad2bd9c4e75b5635a60e984da5d0e6245187f2cd6e8db0ec4c5a92`.
>
> Historical unmarked captures: `status` v1.122.0; `configure-docker` exact v1.119.0 (archive SHA-256 `d9cddd1dbe9a8bea8d5709f90a9ac13c3dd3eb0d0e94e3bc4fae6b27abd6a3db`); other earlier refreshed blocks v1.117.0. All retained historical help fences carry newer markers, which supersede these historical assignments.

Source: <https://docs.gitlab.com/cli/auth/>

Copyable credential-helper opt-in: `glab auth login --setup-git-credential-helper` (the help renderer may split this flag across lines). Review the documented global Git configuration effects before using it.

## login

<!-- help-capture: 2e352a17e:a8175c935815 -->

```text

  Authenticates with a GitLab instance.

  By default, glab stores your credentials in your operating system's
  keyring (macOS Keychain, Windows Credential Manager, or the Secret
  Service on Linux) when one is available. If no keyring is available,
  or if you pass `--insecure-storage`, glab stores them in the global
  configuration file (default `~/.config/glab-cli/config.yml`) as
  plaintext instead. After authentication, all glab commands use the
  stored credentials.

  If you previously signed in and your credentials are stored as
  plaintext in the configuration file, run `glab auth login` again to
  move them into the keyring.

  In CI (when `GITLAB_CI` or `CI` is set), glab stores credentials in the
  configuration file rather than the keyring. Credentials in CI are
  usually supplied through environment variables, and an OS keyring is
  often unavailable there.

  If `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN`, or `OAUTH_TOKEN` are set,
  they take precedence over the stored credentials. When CI auto-login is
  enabled, these variables also override `CI_JOB_TOKEN`. They apply only
  to the host named by `GITLAB_HOST` or `GITLAB_REPO`, and to hosts in the
  configuration file.

  To pass a token on standard input, use `--stdin`.

  On instances where personal access tokens are disabled, sign in with OAuth and use glab as the Git credential helper
  instead of Git Credential Manager. glab automatically refreshes the OAuth token for Git and doesn't need an OAuth
  client secret.

  To configure glab as the Git credential helper non-interactively (for example, in a CI/CD job), use `--setup-git-
  credential-helper`.

  In interactive mode, glab detects GitLab instances from your Git remotes
  and lists them as options, so you do not have to type the hostname manually.

  After you sign in, glab can make the instance your default `host`, which
  glab uses outside a Git repository. glab does this automatically when the
  default is still `gitlab.com` and you have no `gitlab.com` credentials.
  Otherwise, it asks first, or in a non-interactive run prints the
  `glab config set` command to run. glab leaves `host` unchanged in CI,
  or when `GITLAB_HOST`, `GITLAB_URI`, or `GL_HOST` is set.

  When you omit `--hostname` in a non-interactive run, glab authenticates
  with the first of these that applies:

  - The host of the base repository, if you're in a Git repository with a GitLab remote.
  - The `GITLAB_HOST` environment variable, if it's set.
  - The `host` key in your configuration file, if it's set.
  - `gitlab.com`, if none of the above apply.


  USAGE

    glab auth login [--flags]

  EXAMPLES

    # Start interactive setup
    # If in a Git repository, glab detects and suggests GitLab instances from remotes
    glab auth login

    # Authenticate against `gitlab.com` by reading the token from a file
    glab auth login --stdin < myaccesstoken.txt

    # Authenticate with GitLab Self-Managed or GitLab Dedicated
    glab auth login --hostname salsa.debian.org

    # Non-interactive setup
    glab auth login --hostname gitlab.example.org --token glpat-xxx --api-host gitlab.example.org:3443 --api-protoc…

    # Non-interactive setup reading the token from a file
    glab auth login --hostname gitlab.example.org --api-host gitlab.example.org:3443 --api-protocol https --git-pro…

    # Semi-interactive OAuth login, skipping all prompts except browser auth
    glab auth login --hostname gitlab.com --web --git-protocol ssh --container-registry-domains "gitlab.com,gitlab.…

    # Semi-interactive OAuth login for GitLab Self-Managed, with every
    # prompted value supplied by a flag.
    glab auth login --hostname gitlab.example.com --web --api-host gitlab.example.com --ssh-hostname gitlab.example…

    # OAuth device authorization flow for headless environments without a local browser.
    # glab displays a one-time code and verification URL; you authorize on any
    # other device with a browser. Requires GitLab 17.9 or later.
    glab auth login --hostname gitlab.com --device

    # CI/CD setup: for most cases, prefer auto-login over manual login
    GLAB_ENABLE_CI_AUTOLOGIN=true glab release list -R $CI_PROJECT_PATH

    # CI/CD setup with manual login: use when the command does not support CI job tokens, or you need a personal ac…
    glab auth login --hostname $CI_SERVER_FQDN --job-token $CI_JOB_TOKEN --api-protocol $CI_SERVER_PROTOCOL

    # Non-interactive setup that also lets Git push and pull with the same token
    glab auth login --hostname $CI_SERVER_FQDN --token $GITLAB_TOKEN --setup-git-credential-helper

    # Sign in with OAuth and configure glab as the Git credential helper (recommended when personal access tokens a…
    glab config set client_id <CLIENT_ID> --host gitlab.example.com
    glab auth login --hostname gitlab.example.com --web --setup-git-credential-helper

  FLAGS

    -a --api-host                  Hostname for the API endpoint, if different from --hostname. Accepts a hostname or hostname:port. Also skips the API hostname prompt in interactive mode.
    -p --api-protocol              Api protocol. Options: https, http.
    --container-registry-domains   Container registry and image dependency proxy domains, comma-separated.
    --device                       Use the OAuth 2.0 device authorization flow. Useful for headless environments where a local browser is not available. Requires GitLab 17.9 or later.
    -g --git-protocol              Git protocol. Options: ssh, https, http.
    -h --help                      Show help for this command.
    --hostname                     The hostname of the GitLab instance to authenticate with. When omitted, glab prompts in interactive mode, or uses the host resolved from your Git remotes, GITLAB_HOST, and your configuration.
    --insecure-storage             Store the token as plaintext in the configuration file instead of the operating system's keyring.
    -j --job-token                 Ci job token.
    --setup-git-credential-helper  Configure glab as the Git credential helper for this host without prompting. Use this in non-interactive runs, such as CI/CD jobs.
    --ssh-hostname                 Ssh hostname for instances with a different SSH endpoint. A port is not required; Git uses the port from the remote URL. Also skips the SSH hostname prompt in interactive mode.
    --stdin                        Read the token from standard input.
    -t --token                     Your GitLab access token.
    --web                          Skip the login type prompt and use web/OAuth login.

```

### Complete login examples (source, not rendered help)

The exact help capture above retains renderer ellipses for auditability. Do not copy a command containing `…`. The complete examples below come from the matching release-tag `login.go` source, not byte-for-byte rendered output. `glpat-xxx` is an upstream placeholder, not a credential; prefer the `--stdin` form, keep token files outside Git, and never print their contents.

```bash
# Non-interactive setup
glab auth login --hostname gitlab.example.org --token glpat-xxx --api-host gitlab.example.org:3443 --api-protocol https --git-protocol ssh

# Non-interactive setup reading the token from a file
glab auth login --hostname gitlab.example.org --api-host gitlab.example.org:3443 --api-protocol https --git-protocol ssh --stdin < myaccesstoken.txt

# Semi-interactive OAuth login, skipping all prompts except browser auth
glab auth login --hostname gitlab.com --web --git-protocol ssh --container-registry-domains "gitlab.com,gitlab.com:443,registry.gitlab.com"

# Semi-interactive OAuth login for GitLab Self-Managed, with every
# prompted value supplied by a flag.
glab auth login --hostname gitlab.example.com --web --api-host gitlab.example.com --ssh-hostname gitlab.example.com --api-protocol https --git-protocol ssh --container-registry-domains registry.gitlab.example.com

# OAuth device authorization flow for headless environments without a local browser.
# glab displays a one-time code and verification URL; you authorize on any
# other device with a browser. Requires GitLab 17.9 or later.
glab auth login --hostname gitlab.com --device

# CI/CD setup: for most cases, prefer auto-login over manual login
GLAB_ENABLE_CI_AUTOLOGIN=true glab release list -R $CI_PROJECT_PATH

# CI/CD setup with manual login: use when the command does not support CI job tokens, or you need a personal access token
glab auth login --hostname $CI_SERVER_FQDN --job-token $CI_JOB_TOKEN --api-protocol $CI_SERVER_PROTOCOL
```

## logout

<!-- help-capture: 2e352a17e:b4cadddb58a8 -->

```text

  Logs out from a GitLab instance. The credentials for the specified instance
  are removed from the global configuration file (default
  `~/.config/glab-cli/config.yml`) and from the operating system's keyring,
  if a token was stored there.


  USAGE

    glab auth logout [--flags]

  EXAMPLES

    # Log out of a specific instance
    glab auth logout --hostname gitlab.example.com

  FLAGS

    -h --help   Show help for this command.
    --hostname  The hostname of the GitLab instance.

```

## status

<!-- help-capture: 2e352a17e:00cf227a2586 -->

```text

  Verifies and displays information about your authentication state.

  By default, this command checks the authentication state of the GitLab instance
  determined by your current context (`git remote`, `GITLAB_HOST` environment variable,
  or configuration). To check all configured instances, use `--all`.
  To check a specific instance, use `--hostname`.


  USAGE

    glab auth status [--flags]

  EXAMPLES

    # Check authentication status for the instance in your current context
    glab auth status

    # Check authentication status for all configured instances
    glab auth status --all

    # Check authentication status for a specific instance
    glab auth status --hostname gitlab.example.com

    # Display the authentication token alongside the status
    glab auth status --show-token

    # Print the authentication status of all configured instances as JSON
    glab auth status --all --output json

  FLAGS

    -a --all         Check the authentication status of all configured instances.
    -h --help        Show help for this command.
    --hostname       Check the authentication status of a specific instance.
    --jq             Filter JSON output with a jq expression.
    -F --output      Format output as: text, json. (text)
    -t --show-token  Display the authentication token.

```

## configure-docker

<!-- help-capture: 2e352a17e:a075e8640d79 -->

```text

  Configures Docker to use glab for authentication with GitLab
  container registries. This command runs only on Linux and macOS.

  After you run this command, Docker uses glab to obtain credentials
  when it pulls from or pushes to a GitLab container registry.

  Docker looks for the credential helper script by name on your `PATH`. By default, glab installs the script next to the
  glab binary. If that directory is not writable, glab falls back to `~/.local/bin`, then to any other writable
  directory on your `PATH`. If the script lands in a directory that is not on your `PATH`, glab tells you which
  directory to add.


  USAGE

    glab auth configure-docker [--flags]

  EXAMPLES

    # Configure Docker to use glab for GitLab container registry authentication
    glab auth configure-docker

  FLAGS

    -h --help  Show help for this command.

```

## docker-helper

<!-- help-capture: 2e352a17e:1ae2054d60bd -->

```text

  Responds to Docker credential helper requests for GitLab container
  registries and Artifact Registries. Docker invokes this command
  automatically.


  USAGE

    glab auth docker-helper [--flags]

  EXAMPLES

    # Docker invokes the helper automatically; supported actions are 'store', 'get', and 'erase'.
    # Retrieve the stored credentials for a registry:
    echo registry.gitlab.com | glab auth docker-helper get

  FLAGS

    -h --help  Show help for this command.

```

## dpop-gen

<!-- help-capture: 2e352a17e:a8974111a0f9 -->

```text

  Generates a demonstrating-proof-of-possession (DPoP) proof JSON Web Token (JWT).
  DPoP cryptographically binds personal access tokens to their owners.

  Use the JWT with a personal access token (PAT) to authenticate to the GitLab API.
  glab signs the JWT with your SSH private key. The JWT remains valid for five
  minutes. After it expires, generate another one.

  Prerequisites:

  - An SSH key pair in RSA, ed25519, or ECDSA format.
  - Enabled DPoP for your account.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab auth dpop-gen [--flags]

  EXAMPLES

    # Generate a DPoP JWT using an SSH private key and a personal access token
    glab auth dpop-gen --private-key "~/.ssh/id_rsa" --pat "glpat-xxxxxxxxxxxxxxxxxxxx"

    # Generate a DPoP JWT without a PAT (uses the token from 'glab auth login')
    glab auth dpop-gen --private-key "~/.ssh/id_rsa"

    # Generate a DPoP JWT for a different GitLab instance
    glab auth dpop-gen --private-key "~/.ssh/id_rsa" --hostname "https://gitlab.com"

  FLAGS

    -h --help         Show help for this command.
    --hostname        The hostname of the GitLab instance to authenticate with. (gitlab.com)
    --pat             Personal access token (PAT) to generate a DPoP proof for. Defaults to the token set with 'glab auth login'.
    -p --private-key  Location of the private SSH key on the local system.

```

## auth

<!-- help-capture: 2e352a17e:d6d0b26fe684 -->

```text

  Manages authentication for glab against one or more GitLab instances. Use
  these commands to log in, log out, check your authentication status,
  and configure glab as a credential helper for Git and Docker.

  glab can authenticate with a personal access token, an OAuth token from
  a web flow, or a CI job token when running in a GitLab CI/CD job.


  USAGE

    glab auth <command> [command] [--flags]

  COMMANDS

    configure-docker    Register glab as a Docker credential helper.
    docker-helper       A Docker credential helper for GitLab container and artifact registries.
    dpop-gen [--flags]  Generate a DPoP (demonstrating-proof-of-possession) proof JWT. (EXPERIMENTAL)
    login [--flags]     Authenticate with a GitLab instance.
    logout [--flags]    Log out from a GitLab instance.
    status [--flags]    View authentication status.

  FLAGS

    -h --help           Show help for this command.

```

## auth credential-helper

<!-- help-capture: 2e352a17e:e237f870084f -->

```text

  Outputs a JSON object on stdout with `type` set to `success` or `error`.

  An `error` response always has a `code` field. Use it instead of matching on the `message` text, which can change. The
  codes are:

  - `not_authenticated`: glab has no credentials for the host.
  - `unsupported_auth_source`: the authentication method in use does not provide a token.
  - `refresh_failed`: the OAuth2 token could not be refreshed.
  - `keyring_unavailable`: the operating system keyring could not be read or written.
  - `invalid_repo_override`: the `--repo` flag or the `GITLAB_REPO` environment variable is not valid.
  - `unknown`: any other error.

  An `error` response also has `host` whenever glab resolved a host, and `oauth_error` when the OAuth2 server returned
  an error code such as `invalid_grant`.

  Callers must parse the JSON response on stdout to detect `type: "error"` responses rather than relying on the process
  exit code, because credential resolution errors exit with status 0 while flag validation errors exit with a non-zero
  status.


  USAGE

    glab auth credential-helper [--flags]

  FLAGS

    -h --help  Show help for this command.
    -R --repo  Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```
