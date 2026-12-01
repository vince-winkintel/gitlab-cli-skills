# glab artifact-registry command reference

## Linux apt and dnf login

Requires glab v1.134.0 or later. This is a source-backed summary, not a new binary help capture. Historical help below or in references retains its original version and normalization.

`login --apt` and `login --dnf` each select one package manager and require Linux and root access. Approve the host, credential exchange, exact files and package trust changes separately before an operator runs either command. Root has a separate credential context; do not copy tokens into argv, logs, repositories, or reports, and do not change credential storage automatically.

- `--apt --registry https://ar.example.com/acme/debian/packages` writes `/etc/apt/auth.conf.d/packages.conf` with mode `0600`. It receives one token with the selected `--duration` (default 15 minutes, maximum 12 hours). On a terminal it prints manual instructions to download the repository's `key.asc` to `/etc/apt/keyrings/packages.asc`, check its fingerprints against the Artifact Registry UI, and reference that keyring in the suggested `.sources` entry's `Signed-By:` field. Glab does not download or verify the apt signing keys or write the `.sources` file; the operator must separately approve and perform those trust changes, including choosing the suite/component. The printed `curl --user` example expands a token into argv; do not copy it as a secret-safe recipe. Use an independently reviewed credential handoff that keeps tokens out of argv and logs. Names are repository-only: another host/namespace with the same repository name replaces the auth file and can collide with operator-installed keyrings, `.sources` files, and `glab-apt-packages` service/timer names. Check all of these before login or setup.
- Apt also prints suggested systemd service/timer text on a terminal; it does not install or enable either. The timer runs every third of the token duration and after resume, with a 30-second failure retry requiring systemd 244+. It pins `GLAB_CONFIG_DIR` and, when a host was resolved, `GITLAB_HOST`; a system service starts without the interactive HOME/environment. The root timer trusts the pinned config directory and glab executable, including their symlink targets and parent directories. Glab warns about paths changeable by non-root users: `sudo -E` can preserve a user's config path, and `custom_headers` in `config.yml` can execute commands as root during refresh. Resolve these warnings and independently verify root-only write access before approving unit installation; warning checks are not proof of path safety. An interactive environment token or keyring token is not automatically available to it. The printed instructions distinguish config-file credentials from a separately protected `EnvironmentFile=`. Do not adopt plaintext credential storage or install a timer/cron job without separate approval of storage, refresh scope and persistence. A one-shot CI login needs no scheduler.
- `--dnf --registry https://ar.example.com/acme/rpm/packages` needs an existing `/etc/yum.repos.d` directory. It writes `packages.repo`, a root-only token under `/etc/dnf/vars/artoken_{host}_{handle}` (host punctuation is normalized), and public keys under `/etc/pki/rpm-gpg/RPM-GPG-KEY-glab-packages`. It uses root's stored glab credential, ignoring environment-token overrides like the Docker helper. It always requests a 12-hour token, ignores `--duration` with a warning, and does not refresh automatically. Non-root dnf cannot read the token and skips the repository; RHEL 8 `microdnf` does not read that token file.
- Dnf refuses an unmanaged `.repo` file or one for another registry URL. It fetches the repository-selected fingerprints and key material over verified TLS, refuses redirects, requires exactly the selected keys, and retries a fingerprint mismatch once for rotation. A mismatch writes nothing; later filesystem failures can leave partial key/token writes. `skip_tls_verify` is refused; use separately approved CA configuration. The generated repo enables repository-metadata signature verification (`repo_gpgcheck=1`) but sets package signature verification to `gpgcheck=0`; this is not a guarantee that individual RPM signatures are verified. Review that trust model before approving use; do not weaken existing checks to make a download work.

The v1.134.0 source adds an internal ID-token exchange helper with `CI_JOB_TOKEN` fallback and a `build_attribution` result field derived from a non-null `gitlab.job` claim. The helper is not called by the shipped Artifact Registry commands in this tag. Do not assume `ARTIFACT_CENTRAL_ID_TOKEN`, `ARTIFACT_CENTRAL_REQUIRE_BUILD_ATTRIBUTION`, or `--require-build-attribution` changes these commands, or that status now prints attribution. The helper's strict mode, CI-server matching, CA fallback and same-host redirect handling are groundwork, not an additional CLI authentication flow.

Source: [login.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/artifactregistry/login/login.go), [apt.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/artifactregistry/login/apt.go), [apt_systemd.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/artifactregistry/login/apt_systemd.go), [dnf.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/artifactregistry/login/dnf.go), [rpm.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/api/artifactregistry/rpm.go), [keys.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/api/artifactregistry/keys.go), [idtoken.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/api/artifactregistry/idtoken.go), [tokenexchange.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/api/tokenexchange/tokenexchange.go).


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
