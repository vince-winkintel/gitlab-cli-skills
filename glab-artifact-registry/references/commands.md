# glab artifact-registry command reference

Current complete help: [v1.135.0 captures](help-97b6c4d83.md). Older help fences below are historical; their bytes and normalization are retained.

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


> **Help provenance — capture key `9b430a11f`:** official macOS arm64 glab v1.130.0; source commit `9b430a11f95ec78d87f19be071d1c381d8803630`; binary archive SHA-256 `5791b652e774e4eca85afba1ebfd9db8498138c3311e0ed0a39d19590311f232`. Adjacent `9b430a11f` markers preserve complete binary stdout except trailing spaces/tabs, including Fang headings and original product spelling. Existing legacy product-spelling normalization remains separately scoped; it is not byte-exact.

> Capture key `685c1cbd7`: checksum-verified macOS arm64 binary, source commit `685c1cbd74c882e0c93d7011657adde811582ed7`; archive SHA-256 `e77f5756c3c8d9ffeaef0bf234533f395680ab9f128a75cec4c1bd7a1049788c`. Only fences marked `685c1cbd7` use this capture. Normalization removes trailing spaces/tabs only; indentation, blank lines, wrapping, truncation, and product spelling (including `Gitlab`) are preserved. Other fences retain their individual prior provenance.

> Older capture notes below apply only to fences without the `685c1cbd7` marker.

> Unmarked blocks retain the checksum-verified glab v1.115.0 macOS arm64 capture, with terminal padding/trailing whitespace removed and renderer `Gitlab` normalized to `GitLab`; those blocks are not byte-for-byte output. The refreshed parent and `login` blocks preserve renderer spelling verbatim.

## artifact-registry

<!-- help-capture: 685c1cbd7:b3bbaacb94f5 -->

```text

  Exchange a GitLab credential for a short-lived Artifact Registry access
  token, either to check your access, to hand the token to a caller, or to
  configure a package manager to authenticate against the registry.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab artifact-registry <command> [command] [--flags]

  COMMANDS

    get-token [--flags]  Get a short-lived access token for the GitLab Artifact Registry. (EXPERIMENTAL)
    login [--flags]      Authenticate a package manager against the GitLab Artifact Registry. (EXPERIMENTAL)
    status [--flags]     Check your access to the GitLab Artifact Registry. (EXPERIMENTAL)

  FLAGS

    -h --help            Show help for this command.

```

The `glab ar` alias emits the same help surface.

## artifact-registry get-token

<!-- help-capture: 9b430a11f:ef353a3b99a2 -->

```text

  Exchange a GitLab credential for a short-lived access token scoped to the
  GitLab Artifact Registry. The command prints the bare token to stdout,
  so a shell can capture it directly, for example to feed `docker login`.

  Prerequisites:

  - A GitLab Enterprise Edition (EE) instance on GitLab 19.4 or later.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab artifact-registry get-token [--flags]

  EXAMPLES

    # Get a token using the default duration
    glab artifact-registry get-token

    # Get a token valid for one hour
    glab artifact-registry get-token --duration 1h

    # Get a token as JSON, including its expiry
    glab artifact-registry get-token --output json

  FLAGS

    --duration   How long the token should remain valid. Must be between 1s and 12h0m0s. (15m0s)
    -h --help    Show help for this command.
    --hostname   Gitlab hostname to request the token from. Defaults to the configured GitLab instance.
    --jq         Filter JSON output with a jq expression.
    -F --output  Format output as: text, json. (text)

```

## artifact-registry login

<!-- help-capture: 9b430a11f:0c2361019714 -->

```text

  Configure a package manager to authenticate against the GitLab Artifact
  Registry, using a short-lived access token exchanged from your GitLab
  session.

  Use the flag for your package manager:

  - `--docker`: registers `glab` as a Docker credential
    helper for the registry.
  - `--maven`: writes a `<server>` block in
    `~/.m2/settings.xml`, or `--config-file`, keyed by
    `--registry-alias`.
    Reference it from a `<repository>` carrying the same
    `<id>`. The token is written in plain text, so keep a
    `--config-file` out of version control.
  - `--gradle`: writes `{alias}Url`,
    `{alias}Username`, and `{alias}Password` in
    `~/.gradle/gradle.properties`, where `{alias}` is
    `--registry-alias`.
  - `--npm`: writes a `//{host}{path}/:_authToken` entry
    in `~/.npmrc`. You still need to point npm at the registry, with a
    `registry=` or `@scope:registry=` line.
  - `--yarn`: writes an `npmRegistries` entry with `npmAuthToken`
    and `npmAlwaysAuth` in `~/.yarnrc.yml`, for Yarn 2 and later. Set
    an `npmRegistryServer` that matches `--registry`. Rewriting the
    file can change its formatting, like indentation, blank lines, and line endings.
  - `--sbt`: writes a `credentials +=` line in
    `~/.sbt/1.0/credentials.sbt`, which sbt 1.x reads, and the
    same line in `2/credentials.sbt` in the sbt 2.x global base,
    which sbt 2.x reads. That base is `~/.config/sbt`, or
    `%LOCALAPPDATA%\sbt` on Windows, unless
    `SBT_CONFIG_HOME` or `XDG_CONFIG_HOME` moves it.
    On Windows it also writes
    `%LOCALAPPDATA%\sbt\credentials.sbt`. The `sbt.bat`
    of sbt 2.x points every build it starts, on either version, at
    that file only, even when `SBT_CONFIG_HOME` is set.
    The `sbt.version` in a project's
    `project/build.properties` decides which file its build
    reads. An sbt started with any other `-Dsbt.global.base`
    reads none of them. An sbt shell or sbt 2.x server that is
    already running keeps the credentials it loaded, so run
    `reload` in it, or `sbt shutdown`, after you log in.
    To write a different file, pass it with `--config-file`. It
    must be a `.sbt` file that sbt loads, not a properties file
    such as `~/.sbt/.credentials`.

  Token lifetime:

  - `--docker` exchanges a fresh token on every pull or push,
    so `--duration` does not apply.
  - Every other flag writes one token, and nothing refreshes it. Run
    the command again before `--duration` elapses. The default
    is 15 minutes and the maximum is 12 hours.

  Credential resolution:

  - Docker runs the credential helper as its own subprocess, which
    reads your credentials from the configuration file and ignores
    `GITLAB_TOKEN`. This command verifies the login the same
    way, so run `glab auth login` first if no token is stored
    for the host.
  - Every other flag does read `GITLAB_TOKEN`. `glab`
    writes the token into each file itself, so the tool can read it
    without fetching credentials itself.

  Registry and alias selection:

  - Use `--registry` only for a registry the Artifact Registry
    actually backs. If you name a container registry here, it receives the
    wrong token and the error only surfaces on the next pull.
  - `--registry-alias` applies to `--maven` and
    `--gradle` only, because `--npm`, `--sbt`,
    and `--yarn` key their entries on `--registry`
    itself.
    For `--gradle`, use an alias that is a valid identifier
    in your build script: the default is derived from the registry
    host and contains hyphens, which Groovy cannot interpolate as
    `${...}`.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab artifact-registry login [--flags]

  EXAMPLES

    # Configure Docker to authenticate against a registry
    glab artifact-registry login --docker --registry registry.example.com

    # Configure Maven to authenticate against a registry for two hours
    glab artifact-registry login --maven --registry https://ar.example.com --duration 2h

    # Configure Gradle to authenticate against a registry for two hours
    glab artifact-registry login --gradle --registry https://ar.example.com --duration 2h

    # Configure npm to authenticate against a registry for two hours
    glab artifact-registry login --npm --registry https://ar.example.com --duration 2h

    # Configure Yarn 2 or later to authenticate against a registry for two hours
    glab artifact-registry login --yarn --registry https://ar.example.com --duration 2h

    # Configure sbt to authenticate against a registry for two hours
    glab artifact-registry login --sbt --registry https://ar.example.com --duration 2h

    # Configure Maven through a settings.xml passed to mvn with -s
    glab artifact-registry login --maven --registry https://ar.example.com --config-file ~/.m2/ci-settings.xml

  FLAGS

    --config-file     File to write (Maven/sbt only). Defaults to ~/.m2/settings.xml for --maven and the sbt 1.x and 2.x global bases for --sbt, where it replaces every file --sbt writes.
    --docker          Configure Docker to authenticate against the registry. Writes to $DOCKER_CONFIG, or ~/.docker when it is unset.
    --duration        How long the exchanged token should remain valid. Ignored for --docker. (15m0s)
    --gradle          Configure Gradle to authenticate against the registry. Writes to ~/.gradle/gradle.properties.
    -h --help         Show help for this command.
    --hostname        Gitlab hostname to request the token from. Defaults to the configured GitLab instance.
    --maven           Configure Maven to authenticate against the registry. Writes to ~/.m2/settings.xml.
    --npm             Configure npm to authenticate against the registry. Writes to ~/.npmrc.
    --registry        Registry to authenticate against. For --docker, a bare hostname; for others, typically a URL.
    --registry-alias  Alias/Id to register the registry under (Maven/Gradle only). Defaults to a name derived from --registry.
    --sbt             Configure sbt to authenticate against the registry. Writes credentials.sbt to the sbt 1.x and 2.x global bases.
    --yarn            Configure Yarn 2 or later to authenticate against the registry. Writes to ~/.yarnrc.yml. For Yarn 1, use --npm.

  ENVIRONMENT VARIABLES

    DOCKER_CONFIG: the directory holding Docker's config.json, written by --docker. Defaults to ~/.docker.
    GRADLE_USER_HOME: the directory holding gradle.properties, written by --gradle. Defaults to ~/.gradle.
    npm_config_userconfig: the .npmrc written by --npm. Defaults to ~/.npmrc.
    SBT_CONFIG_HOME: the sbt 2.x global base; --sbt writes 2/credentials.sbt in it. Defaults to $XDG_CONFIG_HOME/sbt, else ~/.config/sbt. On Windows, the sbt.bat of sbt 2.x overrides it with %LOCALAPPDATA%\sbt. --sbt skips a blank or relative value of this variable and the next two.
    XDG_CONFIG_HOME: used by --sbt for the sbt 2.x base when SBT_CONFIG_HOME is unset. Not read on Windows.
    LOCALAPPDATA: on Windows, used by --sbt in place of XDG_CONFIG_HOME, and for the base the sbt.bat of sbt 2.x passes.

```

## artifact-registry status

<!-- help-capture: 9b430a11f:a0e837e77a51 -->

```text

  Exchange a GitLab credential for a short-lived Artifact Registry access
  token, then print the token's issuer, subject, audience, and expiry so
  you can confirm which identity and instance you are authenticated as. No
  credentials are written to disk.

  Prerequisites:

  - A GitLab Enterprise Edition (EE) instance on GitLab 19.4 or later.

  This feature is an experiment and is not ready for production use.
  It might be unstable or removed at any time.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab artifact-registry status [--flags]

  EXAMPLES

    # Show Artifact Registry access status
    glab artifact-registry status

    # Show Artifact Registry access status as JSON
    glab artifact-registry status --output json

  FLAGS

    -h --help    Show help for this command.
    --hostname   Gitlab hostname to check. Defaults to the configured GitLab instance.
    --jq         Filter JSON output with a jq expression.
    -F --output  Format output as: text, json. (text)

```
