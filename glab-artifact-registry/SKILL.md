---
name: glab-artifact-registry
description: Exchange GitLab credentials for short-lived Artifact Registry tokens, verify token identity, and configure package-manager authentication with glab. Use when checking GitLab Artifact Registry access, obtaining an ephemeral registry token, or configuring Docker, Maven, Gradle, npm, Yarn, sbt, Go, apt, or dnf for a GitLab Artifact Registry. Triggers on artifact registry, glab artifact-registry, glab ar, get-token, token exchange, registry access status, artifact-registry login, Docker credential helper, Maven registry, Gradle registry, npm auth, sbt credentials.
---

# glab artifact-registry

Current complete help: [v1.135.0 parent, subcommand and alias captures](references/help-97b6c4d83.md). Historical captures below retain their original provenance.

Exchange the active GitLab credential for a short-lived Artifact Registry access token. The command group also accepts the `glab ar` alias. This command group is experimental; verify live help and the target GitLab instance before using it in durable automation.

## Go authentication

Requires glab v1.135.0 or later. `login --go` accepts an HTTPS registry URL and writes a static token to `NETRC` when nonempty, otherwise `~/.netrc`; on Windows an existing `~/_netrc` wins over `~/.netrc`. This matches Go 1.24+ path selection; Go 1.23 and older on Windows read only `_netrc`. Approve the exact file and credential destination before login. The entry uses login `glab` and the URL's host including its port, as typed; paths do not scope netrc credentials. Other repositories on that same host/port can receive the credential.

Glab prepends the matching machine entry and removes the old matching credential pairs using Go's netrc parsing rules; other machines, defaults and macro bodies are retained. The file is written owner-only (`0600`), atomically on POSIX; Windows writes can be observed partially, and concurrent logins can overwrite each other's changes. Check symlinks, parent-directory access and every consumer of the selected netrc privately. Glab does not set `GOPROXY`, `GONOPROXY`, `GOPRIVATE`, `GONOSUMDB` or `GOAUTH`; approve those independently and preserve checksum verification. `GOAUTH=off` or a custom authentication flow can prevent netrc use. Refresh before `--duration` expires (default 15 minutes, maximum 12 hours). `--registry-alias` does not apply; `--config-file` is for Maven/sbt, not Go.

Source: [netrc.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/netrc.go), [linefile.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/linefile.go), [login.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/login.go).

## Linux apt and dnf login

The modes require glab v1.134.0+; checked apt key installation and dnf timer behavior below require v1.135.0+. These are source-backed summaries. Earlier captured help retains its original version and normalization; use the current reference for discovery.

Both modes require Linux and root access. Approve the host, credential exchange, exact files, package trust and any service persistence before an operator runs login. Root has a separate credential context; do not copy tokens into argv, logs, repositories or reports.

### Apt credential and checked signing keys

`--apt` writes `/etc/apt/auth.conf.d/{repository}.conf` with mode `0600`, then downloads `key.asc` over verified TLS and installs checked public keys in `/etc/apt/keyrings/{repository}.asc` (world-readable for `_apt`). It checks every armored key against exactly the repository-selected fingerprints from the Artifact Registry API. That lookup needs `read_repository`; alternatively apt-only repeatable `--key-fingerprint` supplies independently verified 40-hex-character fingerprints (case/spaces normalized). Pins must name every served key, including both keys during rotation, and must be updated in any approved refresh configuration. Without pins a mismatch retries once for rotation. No redirects are followed. The registry client forces TLS verification while retaining configured proxy, CA and client certificate settings; the GitLab token-exchange client remains a separate transport.

The credential is written before key validation. A failed key check leaves the existing keyring unchanged and succeeds with a warning if that path exists; without it the command fails after writing the credential. Success therefore does not prove a fresh key was accepted. Review diagnostics and the intended trust roots. Glab prints the `.sources` entry on a terminal but does not install it; the operator chooses suite/component and approves `Signed-By`. The older printed `curl --user` token-expansion recipe is no longer part of current setup; do not reuse it from historical help because it exposes the expanded token in process arguments.

Apt still only prints systemd service/timer text; login does not install or enable it. The printed timer runs every third of `--duration` and after resume, retries after 30 seconds, and permits at most five starts per interval; restart of oneshot services requires systemd 244+. It carries selected fingerprints, `GLAB_CONFIG_DIR` and the resolved host. It cannot inherit the interactive environment token or unlocked user keyring. Review any separately protected `EnvironmentFile` or root credential provisioning; do not adopt plaintext storage automatically. The root service trusts the executable, config and `custom_headers` commands, including symlink targets and writable ancestors. Apt's warnings do not establish path safety: independently verify root-only write access before approving units. Names are repository-only, so another namespace/host with the same name collides with auth, keyring, sources and service names.

### Dnf credential, trust and installed refresh timer

`--dnf` needs `/etc/yum.repos.d`. It writes `{repository}.repo`, a root-only token in `/etc/dnf/vars/artoken_{host}_{handle}`, and public keys in `/etc/pki/rpm-gpg/RPM-GPG-KEY-glab-{repository}`. It uses stored credentials rather than ordinary environment-token overrides, always requests 12 hours and warns that `--duration` is ignored. Non-root dnf cannot read the token; RHEL 8 `microdnf` does not read this variable file.

On a systemd-booted host, login also writes `glab-dnf-{repository}.service` and `.timer` under `/etc/systemd/system`, reloads systemd, enables/starts the timer and starts the refresh service once. The timer runs every four hours with up to 15 minutes randomized delay and persistent catch-up after downtime; refresh times out after five minutes. The root service pins the glab executable, `GLAB_CONFIG_DIR` and `GITLAB_HOST`; it does not inherit shell proxy/CA variables. Use approved `proxy` and `ca_cert` configuration for its route/trust. A failed initial refresh fails login, but the timer may already be enabled and repository/key/token files may already be written. Diagnose the actual state rather than interpreting the outer error as rollback.

Timer preflight rejects non-root-owned or group/other-writable executable/config paths and ancestors, including sticky directories. It resolves config directory and `config.yml`/`aliases.yml` symlinks and checks both named and resolved paths; Linux supplies the resolved executable path. These checks concern those paths, not every executable or resource referenced by config. Approve `custom_headers` command execution, external CA/client-key paths and protected root credential access independently. Keep the pinned executable/config in place; a warning or successful preflight is not a comprehensive security assessment.

`--no-refresh-timer` is dnf-only in effect: it skips new installation and stops/deletes existing glab units after configuring the repository. That is a persistence change, not a dry run. A host without systemd gets a warning and no timer; refresh the static token before expiry. Hidden `--refresh` is the service's dnf-only operation: it requires an existing repo file, refreshes the token first, and updates checked keys without rewriting administrator edits to `.repo`. Key failure retains old keys but returns an error after token renewal. Normal login refuses unmanaged or differently targeted repo files; refresh only checks existence.

Dnf rejects `skip_tls_verify`, refuses registry redirects, validates exactly the API-selected signing keys and retries a mismatch once. Initial key mismatch writes no files; later filesystem/service failures can leave partial state. Generated repos set `repo_gpgcheck=1` but `gpgcheck=0`: repository metadata is verified, not individual RPM signatures. Review that model without weakening existing checks. Repository-only key/unit names and normalized token-file names can collide; inspect destinations before approving writes.

Source: [apt.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/apt.go), [apt_keyring.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/apt_keyring.go), [apt_systemd.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/apt_systemd.go), [dnf.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/dnf.go), [dnf_timer.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/dnf_timer.go), [client.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/api/client.go).

## CI exported tokens and build attribution

The v1.135.0 source helper implements `ARTIFACT_CENTRAL_TOKEN` first, then an `ARTIFACT_CENTRAL_ID_TOKEN` exchange, then eligible `CI_JOB_TOKEN`/legacy fallback. However, the shipped Artifact Registry commands and Docker helper do not call `Obtain` or `TokenFromEnv` in this tag. Do not assume exporting these variables changes `login`, `get-token`, `status` or Docker credentials; `--require-build-attribution` is not a shipped flag. Existing stored/environment credential rules below still apply.

For future integrations, the internal helper checks the configured API endpoint against `CI_SERVER_URL`, rejects token bytes outside visible non-space ASCII, skips malformed JWS claims and tokens expiring within one minute, and accepts opaque tokens with unknown expiry and no attribution. JWS claims are decoded without signature verification; `build_attribution` means a non-null `gitlab.job` claim, not independently verified provenance. Strict attribution accepts only the exact environment values `true`, `false` or empty, skips an unattributed exported token, and disallows legacy fallback. ID-token exchange HTTP 409 does not fall back. Exported tokens are reused as-is: requested duration does not extend their lifetime. These are internal implementation limits, not an active command authentication contract or new status output.

Source: [idtoken.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/api/artifactregistry/idtoken.go), [tokenexchange.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/api/tokenexchange/tokenexchange.go), [login.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/login.go), [gettoken.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/gettoken/gettoken.go), [status.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/status/status.go), [artifact_registry.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/auth/docker/artifact_registry.go).

## Maven and sbt destination files

`login --config-file <path>` applies only to `--maven` or `--sbt`; other package-manager modes reject it, as does an explicitly empty path. It writes only that file, leaving the default destinations alone. Approve the token exchange and exact destination before running login; these files contain a live credential and must stay outside repositories and logs. A project-specific Maven settings file must also be selected by the consuming build, for example with Maven's `--settings` option. For sbt with `-Dsbt.global.base`, select the `credentials.sbt` file inside that actual base.

Without `--config-file`, sbt writes `~/.sbt/1.0/credentials.sbt` plus `<base>/2/credentials.sbt`. For sbt 2.x, `<base>` uses the first valid absolute override: `SBT_CONFIG_HOME`, then `XDG_CONFIG_HOME/sbt` on macOS/Linux or `%LOCALAPPDATA%\sbt` on Windows, then `~/.config/sbt` as the fallback. On Windows, glab uses `LOCALAPPDATA` instead of `XDG_CONFIG_HOME`; it does not consult `XDG_CONFIG_HOME` for this base. Blank or relative overrides are skipped with a warning because sbt can resolve them differently. On Windows, absolute `LOCALAPPDATA` also gets `sbt/credentials.sbt` for the sbt 2.x batch launcher. Inspect every reported destination: a later write can fail after an earlier file already received the token.

Credentials use realm `artifact-registry`, username `__token__`, and the lowercased hostname without its port. Existing matching active entries are refreshed. An already-running sbt shell/server keeps its old credentials until `reload` or `sbt shutdown`; refresh the token and reload before retrying an expired-token build.

```bash
# After approving the exchange and the destination outside version control
glab artifact-registry login --maven --registry https://ar.example.com \
  --registry-alias gitlab-ar --config-file /secure/build-settings.xml
glab artifact-registry login --sbt --registry https://ar.example.com \
  --config-file /secure/sbt-global/credentials.sbt
```

## Prerequisites

- GitLab Enterprise Edition 19.4 or later.
- `glab` is authenticated to the intended hostname.

The token is ephemeral but still a credential. Never print it in logs, store it in a repository, include it in command arguments, or paste it into issue/MR content.

## Check access first

`status` performs the token exchange and prints non-secret identity metadata: issuer, subject, audience, and expiry. Each check mints and immediately discards a server-side token; prefer JSON for automation and do not call it in a tight loop.

```bash
glab artifact-registry status --hostname gitlab.example.com --output json

# Extract only non-secret expiry metadata
glab artifact-registry status \
  --hostname gitlab.example.com \
  --output json \
  --jq '.expires_at'
```

Confirm that the issuer, subject, and audience identify the intended instance, actor, and registry before requesting a token for another process.

## Request a short-lived token

Text output is the bare token on stdout so a shell can capture or pipe it. Default duration is 15 minutes; accepted durations range from 1 second through 12 hours. Use the shortest duration that covers the operation.

```bash
# Avoid command tracing and keep the token only in a process-local variable
set +x
artifact_token="$(glab artifact-registry get-token \
  --hostname gitlab.example.com \
  --duration 15m)"

# Feed via stdin, not as a command-line argument. Obtain the registry host and
# required username from the target registry's documentation or administrator.
printf '%s' "$artifact_token" | \
  docker login <artifact-registry-host> \
    --username '<registry-username>' \
    --password-stdin
unset artifact_token
```

Use `--output json` only when a consumer also needs the expiry. Treat the JSON document as secret because it contains the token. Do not pass `--jq` expressions that print the token into logs.

## Configure package-manager authentication

`glab artifact-registry login` configures exactly one package manager per run:

- With glab v1.134.0+, `--apt` or `--dnf` configures Linux system package-manager authentication; see [destinations, signing and refresh boundaries above](#linux-apt-and-dnf-login). Each needs separate approval for root-owned files and credential context.
- With glab v1.135.0+, `--go` writes an HTTPS host/port credential to the selected netrc; see [Go authentication](#go-authentication).
- `--docker` installs the `docker-credential-glab` shim and registers `glab` under Docker's per-registry `credHelpers`.
- `--maven` writes a `<server>` block to `~/.m2/settings.xml`, keyed by `--registry-alias`; the consuming `<repository>` must use the same `<id>`.
- `--gradle` writes `{alias}Url`, `{alias}Username`, and `{alias}Password` to `~/.gradle/gradle.properties`, where `{alias}` is `--registry-alias`.
- `--npm` writes a `//{host}{path}/:_authToken` entry to `~/.npmrc`; you must still configure `registry=` or `@scope:registry=` to point npm at the registry.
- `--yarn` configures Yarn 2 or later in `~/.yarnrc.yml`: an `npmRegistries` entry holds `npmAuthToken` and `npmAlwaysAuth`. Set a matching `npmRegistryServer` separately. For Yarn 1 use `--npm`. Existing `npmScopes` credentials can override the registry token; inspect the warning and review the scope before changing it. Rewriting YAML can change formatting.
- `--sbt` writes credentials for both sbt 1.x and 2.x; see [destination and reload rules above](#maven-and-sbt-destination-files). `--config-file` selects one file instead.

```bash
# Show only the destination path, then check the stored GitLab identity
printf 'Docker config: %s\n' "${DOCKER_CONFIG:-$HOME/.docker}/config.json"
glab auth status --hostname gitlab.example.com

# Configure only the verified Artifact Registry hostname
glab artifact-registry login \
  --hostname gitlab.example.com \
  --docker \
  --registry registry.example.com

# Configure Maven for a two-hour token
glab artifact-registry login \
  --hostname gitlab.example.com \
  --maven \
  --registry https://ar.example.com \
  --registry-alias gitlab-ar \
  --duration 2h
```

Safety and compatibility rules:

- For `--docker`, `--registry` must be a bare hostname, optionally with a port. For Maven, Gradle, npm, Yarn, and sbt, `--registry` is typically a URL.
- Docker exchanges a fresh token for every pull or push, so `--duration` does not apply. Maven, Gradle, npm, Yarn, sbt, and Go receive one static token; rerun the command before `--duration` elapses.
- The Docker helper subprocess intentionally ignores `GITLAB_TOKEN`. It normally reads a token stored by `glab auth login`; inside a GitLab CI job, it also honors `CI_JOB_TOKEN` when CI auto-login is enabled with `GLAB_ENABLE_CI_AUTOLOGIN=true`. Maven, Gradle, npm, Yarn, sbt, Go, and apt login paths can read `GITLAB_TOKEN` because `glab` writes the exchanged token into each tool's config file.
- Use this only for a registry actually backed by GitLab Artifact Registry. Misclassifying a normal container registry can make every pull fail because an exchanged Artifact Registry token takes precedence.
- Review the destination config path before writing: `${DOCKER_CONFIG:-$HOME/.docker}/config.json`, `~/.m2/settings.xml`, `~/.gradle/gradle.properties`, `~/.npmrc`, `~/.yarnrc.yml`, the sbt destination files listed above (or the explicit `--config-file`), or the Go netrc path above.
- `--registry-alias` applies only to Maven and Gradle. For Gradle, choose an alias that is a valid identifier in the build script; the derived default can contain hyphens.
- Re-running the command for the same registry refreshes or replaces the matching entry. After configuration, test a non-destructive package-manager operation against the intended host without printing credentials.

## Troubleshooting

- **Unsupported or not found:** verify GitLab EE 19.4+ with the instance administrator.
- **Wrong issuer/subject/audience:** stop; re-check `--hostname`, environment-token precedence, and `glab auth status --hostname <host>`.
- **Duration rejected:** use a Go-style duration between `1s` and `12h`.
- **Expired token:** request a new short-lived token; do not persist or attempt to refresh the old one.
- **Stored-token error during Docker setup:** run `glab auth login --hostname <host>`; an environment-only token is not used by the Docker helper.
- **Credential-helper conflict:** use the [status-only Docker diagnostic in glab-auth](../glab-auth/SKILL.md#docker-helper-diagnostic) for the exact registry key. The config path is `${DOCKER_CONFIG:-$HOME/.docker}/config.json`. Do not display the file or raw helper values in agent output, logs, or chat. Keep the current helper unless the operator explicitly approves a migration. If this standalone install lacks glab-auth, Python 3, or a Bash-compatible shell, stop the optional diagnostic; do not fall back to displaying configuration or credential-helper output. Ask the operator to inspect the selected registry privately and report only `glab`, `glab-cli`, `not configured`, or `different helper configured`. Keep any backup private and outside the repository.
- **Build tool still unauthenticated:** verify the tool reads the file that `glab artifact-registry login` wrote, and that its registry URL or repository ID matches the written key.

See [references/commands.md](references/commands.md) for captured command help.
