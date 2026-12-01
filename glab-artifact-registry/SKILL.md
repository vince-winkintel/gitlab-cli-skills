---
name: glab-artifact-registry
description: Exchange GitLab credentials for short-lived Artifact Registry tokens, verify token identity, and configure package-manager authentication with glab. Use when checking GitLab Artifact Registry access, obtaining an ephemeral registry token, or configuring Docker, Maven, Gradle, npm, Yarn, sbt, apt, or dnf for a GitLab Artifact Registry. Triggers on artifact registry, glab artifact-registry, glab ar, get-token, token exchange, registry access status, artifact-registry login, Docker credential helper, Maven registry, Gradle registry, npm auth, sbt credentials.
---

# glab artifact-registry

Exchange the active GitLab credential for a short-lived Artifact Registry access token. The command group also accepts the `glab ar` alias. This command group is experimental; verify live help and the target GitLab instance before using it in durable automation.

## Linux apt and dnf login

Requires glab v1.134.0 or later. This is a source-backed summary, not a new binary help capture. Historical help below or in references retains its original version and normalization.

`login --apt` and `login --dnf` each select one package manager and require Linux and root access. Approve the host, credential exchange, exact files and package trust changes separately before an operator runs either command. Root has a separate credential context; do not copy tokens into argv, logs, repositories, or reports, and do not change credential storage automatically.

- `--apt --registry https://ar.example.com/acme/debian/packages` writes `/etc/apt/auth.conf.d/packages.conf` with mode `0600`. It receives one token with the selected `--duration` (default 15 minutes, maximum 12 hours). On a terminal it prints manual instructions to download the repository's `key.asc` to `/etc/apt/keyrings/packages.asc`, check its fingerprints against the Artifact Registry UI, and reference that keyring in the suggested `.sources` entry's `Signed-By:` field. Glab does not download or verify the apt signing keys or write the `.sources` file; the operator must separately approve and perform those trust changes, including choosing the suite/component. The printed `curl --user` example expands a token into argv; do not copy it as a secret-safe recipe. Use an independently reviewed credential handoff that keeps tokens out of argv and logs. Names are repository-only: another host/namespace with the same repository name replaces the auth file and can collide with operator-installed keyrings, `.sources` files, and `glab-apt-packages` service/timer names. Check all of these before login or setup.
- Apt also prints suggested systemd service/timer text on a terminal; it does not install or enable either. The timer runs every third of the token duration and after resume, with a 30-second failure retry requiring systemd 244+. It pins `GLAB_CONFIG_DIR` and, when a host was resolved, `GITLAB_HOST`; a system service starts without the interactive HOME/environment. The root timer trusts the pinned config directory and glab executable, including their symlink targets and parent directories. Glab warns about paths changeable by non-root users: `sudo -E` can preserve a user's config path, and `custom_headers` in `config.yml` can execute commands as root during refresh. Resolve these warnings and independently verify root-only write access before approving unit installation; warning checks are not proof of path safety. An interactive environment token or keyring token is not automatically available to it. The printed instructions distinguish config-file credentials from a separately protected `EnvironmentFile=`. Do not adopt plaintext credential storage or install a timer/cron job without separate approval of storage, refresh scope and persistence. A one-shot CI login needs no scheduler.
- `--dnf --registry https://ar.example.com/acme/rpm/packages` needs an existing `/etc/yum.repos.d` directory. It writes `packages.repo`, a root-only token under `/etc/dnf/vars/artoken_{host}_{handle}` (host punctuation is normalized), and public keys under `/etc/pki/rpm-gpg/RPM-GPG-KEY-glab-packages`. It uses root's stored glab credential, ignoring environment-token overrides like the Docker helper. It always requests a 12-hour token, ignores `--duration` with a warning, and does not refresh automatically. Non-root dnf cannot read the token and skips the repository; RHEL 8 `microdnf` does not read that token file.
- Dnf refuses an unmanaged `.repo` file or one for another registry URL. It fetches the repository-selected fingerprints and key material over verified TLS, refuses redirects, requires exactly the selected keys, and retries a fingerprint mismatch once for rotation. A mismatch writes nothing; later filesystem failures can leave partial key/token writes. `skip_tls_verify` is refused; use separately approved CA configuration. The generated repo enables repository-metadata signature verification (`repo_gpgcheck=1`) but sets package signature verification to `gpgcheck=0`; this is not a guarantee that individual RPM signatures are verified. Review that trust model before approving use; do not weaken existing checks to make a download work.

The v1.134.0 source adds an internal ID-token exchange helper with `CI_JOB_TOKEN` fallback and a `build_attribution` result field derived from a non-null `gitlab.job` claim. The helper is not called by the shipped Artifact Registry commands in this tag. Do not assume `ARTIFACT_CENTRAL_ID_TOKEN`, `ARTIFACT_CENTRAL_REQUIRE_BUILD_ATTRIBUTION`, or `--require-build-attribution` changes these commands, or that status now prints attribution. The helper's strict mode, CI-server matching, CA fallback and same-host redirect handling are groundwork, not an additional CLI authentication flow.

Source: [login.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/artifactregistry/login/login.go), [apt.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/artifactregistry/login/apt.go), [apt_systemd.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/artifactregistry/login/apt_systemd.go), [dnf.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/artifactregistry/login/dnf.go), [rpm.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/api/artifactregistry/rpm.go), [keys.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/api/artifactregistry/keys.go), [idtoken.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/api/artifactregistry/idtoken.go), [tokenexchange.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/api/tokenexchange/tokenexchange.go).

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
- Docker exchanges a fresh token for every pull or push, so `--duration` does not apply. Maven, Gradle, npm, Yarn, and sbt receive one static token; rerun the command before `--duration` elapses.
- The Docker helper subprocess intentionally ignores `GITLAB_TOKEN`. It normally reads a token stored by `glab auth login`; inside a GitLab CI job, it also honors `CI_JOB_TOKEN` when CI auto-login is enabled with `GLAB_ENABLE_CI_AUTOLOGIN=true`. Maven, Gradle, npm, Yarn, and sbt login paths can read `GITLAB_TOKEN` because `glab` writes the exchanged token into each tool's config file.
- Use this only for a registry actually backed by GitLab Artifact Registry. Misclassifying a normal container registry can make every pull fail because an exchanged Artifact Registry token takes precedence.
- Review the destination config path before writing: `${DOCKER_CONFIG:-$HOME/.docker}/config.json`, `~/.m2/settings.xml`, `~/.gradle/gradle.properties`, `~/.npmrc`, `~/.yarnrc.yml`, or the sbt destination files listed above (or the explicit `--config-file`).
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
