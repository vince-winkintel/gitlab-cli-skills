# Captured glab-artifact-registry help

> **Immutable help provenance — capture key `97b6c4d83`:** official glab v1.135.0 darwin arm64 binary, source commit `97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f`; archive SHA-256 `23b8caeb479cc778580842160105880a5023ff29b562ce4d0f562c47c60e49e5`; executable SHA-256 `bc92ae0e16d3e5e3a9d41d184194dc8502463fa6b78ea314e15440a8ed228280`. Archive verified against the official release checksums. Explicit `glab help …` dispatch and version only, each in fresh credential-free HOME/config/cwd with update checks and telemetry disabled. Additional sandbox network denial was unavailable; enforced network isolation is not claimed. Complete stdout is preserved after removing trailing spaces/tabs only; uppercase Fang headings, blank lines, indentation, wrapping, truncation and spelling remain intact.

[Current operational guidance and compatibility minima](../SKILL.md) take precedence over older captures. This file records the version above; earlier files retain their own immutable provenance and documented canonical-spelling normalization, which is not byte-exact. Upstream command examples in these inert help captures do not authorize execution, credential/trust writes, installation, services, uploads or publication.

## glab artifact-registry

<!-- help-capture: 97b6c4d83:a35c27573b7c -->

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

## glab artifact-registry login

<!-- help-capture: 97b6c4d83:39bb6f23049c -->

```text

  Configure a package manager to authenticate against the GitLab Artifact
  Registry, using a short-lived access token exchanged from your GitLab
  session.

  Use the flag for your package manager:

  - `--docker`: registers `glab` as a Docker credential
    helper for the registry.
  - `--dnf`: configures dnf for an RPM repository. Pass the
    repository URL, `https://{host}/{handle}/rpm/{repository}`, as
    `--registry`. It writes `/etc/yum.repos.d/{repository}.repo`,
    the token in `/etc/dnf/vars/artoken_{host}_{handle}`, readable by
    root only, and the repository's public keys in
    `/etc/pki/rpm-gpg/RPM-GPG-KEY-glab-{repository}`, so it must run
    as root. It trusts only keys whose fingerprints match the ones the
    repository selects in the Artifact Registry API, and writes nothing
    if they differ. It refuses to replace a `.repo` file that it did
    not write. A `dnf` run without root cannot read the token and
    skips the repository. `microdnf` on RHEL 8 does not read the
    token file.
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
  - `--go`: writes a `machine` entry for the registry's host
    and port in `~/.netrc`, or `NETRC`, replacing any earlier
    entry for it. The registry must use `https`, because the go
    command sends credentials only over HTTPS. You still need to set
    `GOPROXY` to the registry, `GONOPROXY=none`, and
    `GONOSUMDB` to your private module path prefixes.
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
  - `--apt`: on Linux, writes
    `/etc/apt/auth.conf.d/{repository}.conf` with mode `0600`,
    so run it as root. Root needs its own GitLab credential, because
    `sudo` resets `HOME` and drops `GITLAB_TOKEN`. Run
    `sudo glab auth login` first, or pass
    `sudo --preserve-env=GITLAB_TOKEN,GITLAB_HOST`. `glab`
    sends `GITLAB_TOKEN` only to the default host, so set
    `GITLAB_HOST` to your GitLab host unless it is GitLab.com.
    `--registry` is the
    https URL of the Debian repository,
    which ends in `/{namespace}/debian/{repository}`. The command
    also downloads the repository's public keys from `key.asc` into
    `/etc/apt/keyrings/{repository}.asc`. Before it writes them, it
    checks every key against the fingerprints of the repository's
    selected signing keys. It reads those fingerprints from the Artifact
    Registry API, which needs the `read_repository` permission. To
    skip the read, pass each fingerprint the Artifact Registry UI shows
    with `--key-fingerprint`. Each run downloads the keys again.
    With fingerprints from the API, a key rotation needs no extra step.
    With `--key-fingerprint`, the flags must name exactly the keys
    `key.asc` serves, so every run fails the key check during a
    rotation until you change them: add the new key's fingerprint when
    `key.asc` starts to serve it, and remove the old one when it
    stops. The same goes for the flags in the timer or cron line. When
    the keyring already exists, a failed key check is a warning: the
    command keeps the old keyring and still succeeds. On a terminal, the
    command prints the `.sources` entry to add. You choose its suite and
    component. The files are named after the repository only, so one
    machine can use one repository of each name: logging in to a second
    repository with the same name, in another namespace or on another
    host, replaces the first one's files. It also prints
    a systemd service and timer that re-run the command every third of
    `--duration` and after a resume from suspend, and retry a
    failed run after 30 seconds, at most five starts in each interval.
    The retry needs systemd 244 or later.
    The timer cannot see
    this login's `GITLAB_TOKEN` or a token in the keyring. It
    reads a token from glab's configuration file, which
    `sudo glab auth login --insecure-storage` writes, or from an
    `EnvironmentFile=`. The printed text says which one this
    login needs. The service sets
    `GLAB_CONFIG_DIR` and `GITLAB_HOST` to what this login
    used, because a system service starts from `/` with no
    `HOME` and none of your environment.
    `glab` does not install them. On a machine without
    systemd, a cron line does the same, for example
    `0 * * * * root /usr/bin/glab artifact-registry login --apt --registry <url> --duration 2h`
    in `/etc/cron.d/glab-apt`. A CI job that logs in once needs
    neither.

  Token lifetime:

  - `--docker` exchanges a fresh token on every pull or push,
    so `--duration` does not apply.
  - `--dnf` always requests a 12-hour token, so
    `--duration` does not apply. On a host running systemd, it
    installs `glab-dnf-{repository}.timer`, which
    refreshes the token every 4 hours, and updates the key file when
    the repository's keys change, as in a key rotation. The timer
    runs this `glab` as root with the same configuration
    directory, so keep both where they are. It refuses either one if a
    user other than root could change it, because that user would get
    root. It does not see proxy or CA variables, such as
    `HTTPS_PROXY`, from the shell you log in from: set the
    `proxy` and `ca_cert` keys in glab's configuration
    instead. Login runs the timer's service once and fails if that
    refresh fails. Pass `--no-refresh-timer` to skip the timer,
    for example in a container, or to remove one an earlier login
    installed, and run the command again before the token expires.
  - Every other flag writes one token, and nothing refreshes it. Run
    the command again before `--duration` elapses, or, for
    `--apt`, install the systemd timer it prints. The default
    is 15 minutes and the maximum is 12 hours.

  Credential resolution:

  - Docker runs the credential helper as its own subprocess, which
    reads your credentials from the configuration file and ignores
    `GITLAB_TOKEN`. This command verifies the login the same
    way, so run `glab auth login` first if no token is stored
    for the host.
  - `--dnf` also reads only the configuration file, and runs as
    root, so it reads root's: run `sudo glab auth login` first.
  - Every other flag does read `GITLAB_TOKEN`. `glab`
    writes the token into each file itself, so the tool can read it
    without fetching credentials itself.

  Registry and alias selection:

  - Use `--registry` only for a registry the Artifact Registry
    actually backs. If you name a container registry here, it receives the
    wrong token and the error only surfaces on the next pull.
  - `--registry-alias` applies to `--maven` and
    `--gradle` only, because `--npm`, `--sbt`,
    `--go`, and `--yarn` key their entries on `--registry`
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

    # Configure dnf for an RPM repository
    sudo glab artifact-registry login --dnf --registry https://ar.example.com/my-handle/rpm/my-repository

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

    # Configure Go to authenticate against a Go repository for two hours
    glab artifact-registry login --go --registry https://ar.example.com/acme/go/modules --duration 2h

    # Configure apt to authenticate against a Debian repository for two hours
    sudo --preserve-env=GITLAB_TOKEN,GITLAB_HOST glab artifact-registry login --apt --registry https://ar.example.c…

    # Configure Maven through a settings.xml passed to mvn with -s
    glab artifact-registry login --maven --registry https://ar.example.com --config-file ~/.m2/ci-settings.xml

  FLAGS

    --apt               Configure apt to authenticate against a Debian repository. Linux only. Writes /etc/apt/auth.conf.d/{repository}.conf and /etc/apt/keyrings/{repository}.asc, so run it as root.
    --config-file       File to write (Maven/sbt only). Defaults to ~/.m2/settings.xml for --maven and the sbt 1.x and 2.x global bases for --sbt, where it replaces every file --sbt writes.
    --dnf               Configure dnf for an RPM repository. Writes under /etc/yum.repos.d, /etc/dnf/vars, /etc/pki/rpm-gpg, and, for its refresh timer, /etc/systemd/system, so it needs root.
    --docker            Configure Docker to authenticate against the registry. Writes to $DOCKER_CONFIG, or ~/.docker when it is unset.
    --duration          How long the exchanged token should remain valid. Ignored for --docker and --dnf. (15m0s)
    --go                Configure Go to authenticate against the registry. Writes to $NETRC, or ~/.netrc when it is unset (an existing ~/_netrc on Windows).
    --gradle            Configure Gradle to authenticate against the registry. Writes to ~/.gradle/gradle.properties.
    -h --help           Show help for this command.
    --hostname          Gitlab hostname to request the token from. Defaults to the configured GitLab instance.
    --key-fingerprint   Fingerprint of a repository signing key to trust (apt only). Repeat for each selected key. Skips reading the fingerprints from the Artifact Registry API, which needs read_repository.
    --maven             Configure Maven to authenticate against the registry. Writes to ~/.m2/settings.xml.
    --no-refresh-timer  With --dnf, do not install the systemd timer that refreshes the token, and remove one an earlier login installed.
    --npm               Configure npm to authenticate against the registry. Writes to ~/.npmrc.
    --registry          Registry to authenticate against. For --docker, a bare hostname; for --dnf, the repository URL; for others, typically a URL.
    --registry-alias    Alias/Id to register the registry under (Maven/Gradle only). Defaults to a name derived from --registry.
    --sbt               Configure sbt to authenticate against the registry. Writes credentials.sbt to the sbt 1.x and 2.x global bases.
    --yarn              Configure Yarn 2 or later to authenticate against the registry. Writes to ~/.yarnrc.yml. For Yarn 1, use --npm.

  ENVIRONMENT VARIABLES

    DOCKER_CONFIG: the directory holding Docker's config.json, written by --docker. Defaults to ~/.docker.
    GRADLE_USER_HOME: the directory holding gradle.properties, written by --gradle. Defaults to ~/.gradle.
    npm_config_userconfig: the .npmrc written by --npm. Defaults to ~/.npmrc.
    SBT_CONFIG_HOME: the sbt 2.x global base; --sbt writes 2/credentials.sbt in it. Defaults to $XDG_CONFIG_HOME/sbt, else ~/.config/sbt. On Windows, the sbt.bat of sbt 2.x overrides it with %LOCALAPPDATA%\sbt. --sbt skips a blank or relative value of this variable and the next two.
    XDG_CONFIG_HOME: used by --sbt for the sbt 2.x base when SBT_CONFIG_HOME is unset. Not read on Windows.
    LOCALAPPDATA: on Windows, used by --sbt in place of XDG_CONFIG_HOME, and for the base the sbt.bat of sbt 2.x passes.
    NETRC: the file written by --go. Defaults to ~/.netrc, or on Windows an existing ~/_netrc.
    GLAB_CONFIG_DIR: the configuration directory the --dnf refresh timer reads. --dnf writes the one in effect at login into the timer's service.

```

## glab artifact-registry get-token

<!-- help-capture: 97b6c4d83:f1a396535a65 -->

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

## glab artifact-registry status

<!-- help-capture: 97b6c4d83:ff25f732fbc1 -->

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

## glab ar

<!-- help-capture: 97b6c4d83:5244c0472942 -->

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

## glab ar login

<!-- help-capture: 97b6c4d83:5c0d182e75ab -->

```text

  Configure a package manager to authenticate against the GitLab Artifact
  Registry, using a short-lived access token exchanged from your GitLab
  session.

  Use the flag for your package manager:

  - `--docker`: registers `glab` as a Docker credential
    helper for the registry.
  - `--dnf`: configures dnf for an RPM repository. Pass the
    repository URL, `https://{host}/{handle}/rpm/{repository}`, as
    `--registry`. It writes `/etc/yum.repos.d/{repository}.repo`,
    the token in `/etc/dnf/vars/artoken_{host}_{handle}`, readable by
    root only, and the repository's public keys in
    `/etc/pki/rpm-gpg/RPM-GPG-KEY-glab-{repository}`, so it must run
    as root. It trusts only keys whose fingerprints match the ones the
    repository selects in the Artifact Registry API, and writes nothing
    if they differ. It refuses to replace a `.repo` file that it did
    not write. A `dnf` run without root cannot read the token and
    skips the repository. `microdnf` on RHEL 8 does not read the
    token file.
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
  - `--go`: writes a `machine` entry for the registry's host
    and port in `~/.netrc`, or `NETRC`, replacing any earlier
    entry for it. The registry must use `https`, because the go
    command sends credentials only over HTTPS. You still need to set
    `GOPROXY` to the registry, `GONOPROXY=none`, and
    `GONOSUMDB` to your private module path prefixes.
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
  - `--apt`: on Linux, writes
    `/etc/apt/auth.conf.d/{repository}.conf` with mode `0600`,
    so run it as root. Root needs its own GitLab credential, because
    `sudo` resets `HOME` and drops `GITLAB_TOKEN`. Run
    `sudo glab auth login` first, or pass
    `sudo --preserve-env=GITLAB_TOKEN,GITLAB_HOST`. `glab`
    sends `GITLAB_TOKEN` only to the default host, so set
    `GITLAB_HOST` to your GitLab host unless it is GitLab.com.
    `--registry` is the
    https URL of the Debian repository,
    which ends in `/{namespace}/debian/{repository}`. The command
    also downloads the repository's public keys from `key.asc` into
    `/etc/apt/keyrings/{repository}.asc`. Before it writes them, it
    checks every key against the fingerprints of the repository's
    selected signing keys. It reads those fingerprints from the Artifact
    Registry API, which needs the `read_repository` permission. To
    skip the read, pass each fingerprint the Artifact Registry UI shows
    with `--key-fingerprint`. Each run downloads the keys again.
    With fingerprints from the API, a key rotation needs no extra step.
    With `--key-fingerprint`, the flags must name exactly the keys
    `key.asc` serves, so every run fails the key check during a
    rotation until you change them: add the new key's fingerprint when
    `key.asc` starts to serve it, and remove the old one when it
    stops. The same goes for the flags in the timer or cron line. When
    the keyring already exists, a failed key check is a warning: the
    command keeps the old keyring and still succeeds. On a terminal, the
    command prints the `.sources` entry to add. You choose its suite and
    component. The files are named after the repository only, so one
    machine can use one repository of each name: logging in to a second
    repository with the same name, in another namespace or on another
    host, replaces the first one's files. It also prints
    a systemd service and timer that re-run the command every third of
    `--duration` and after a resume from suspend, and retry a
    failed run after 30 seconds, at most five starts in each interval.
    The retry needs systemd 244 or later.
    The timer cannot see
    this login's `GITLAB_TOKEN` or a token in the keyring. It
    reads a token from glab's configuration file, which
    `sudo glab auth login --insecure-storage` writes, or from an
    `EnvironmentFile=`. The printed text says which one this
    login needs. The service sets
    `GLAB_CONFIG_DIR` and `GITLAB_HOST` to what this login
    used, because a system service starts from `/` with no
    `HOME` and none of your environment.
    `glab` does not install them. On a machine without
    systemd, a cron line does the same, for example
    `0 * * * * root /usr/bin/glab artifact-registry login --apt --registry <url> --duration 2h`
    in `/etc/cron.d/glab-apt`. A CI job that logs in once needs
    neither.

  Token lifetime:

  - `--docker` exchanges a fresh token on every pull or push,
    so `--duration` does not apply.
  - `--dnf` always requests a 12-hour token, so
    `--duration` does not apply. On a host running systemd, it
    installs `glab-dnf-{repository}.timer`, which
    refreshes the token every 4 hours, and updates the key file when
    the repository's keys change, as in a key rotation. The timer
    runs this `glab` as root with the same configuration
    directory, so keep both where they are. It refuses either one if a
    user other than root could change it, because that user would get
    root. It does not see proxy or CA variables, such as
    `HTTPS_PROXY`, from the shell you log in from: set the
    `proxy` and `ca_cert` keys in glab's configuration
    instead. Login runs the timer's service once and fails if that
    refresh fails. Pass `--no-refresh-timer` to skip the timer,
    for example in a container, or to remove one an earlier login
    installed, and run the command again before the token expires.
  - Every other flag writes one token, and nothing refreshes it. Run
    the command again before `--duration` elapses, or, for
    `--apt`, install the systemd timer it prints. The default
    is 15 minutes and the maximum is 12 hours.

  Credential resolution:

  - Docker runs the credential helper as its own subprocess, which
    reads your credentials from the configuration file and ignores
    `GITLAB_TOKEN`. This command verifies the login the same
    way, so run `glab auth login` first if no token is stored
    for the host.
  - `--dnf` also reads only the configuration file, and runs as
    root, so it reads root's: run `sudo glab auth login` first.
  - Every other flag does read `GITLAB_TOKEN`. `glab`
    writes the token into each file itself, so the tool can read it
    without fetching credentials itself.

  Registry and alias selection:

  - Use `--registry` only for a registry the Artifact Registry
    actually backs. If you name a container registry here, it receives the
    wrong token and the error only surfaces on the next pull.
  - `--registry-alias` applies to `--maven` and
    `--gradle` only, because `--npm`, `--sbt`,
    `--go`, and `--yarn` key their entries on `--registry`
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

    # Configure dnf for an RPM repository
    sudo glab artifact-registry login --dnf --registry https://ar.example.com/my-handle/rpm/my-repository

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

    # Configure Go to authenticate against a Go repository for two hours
    glab artifact-registry login --go --registry https://ar.example.com/acme/go/modules --duration 2h

    # Configure apt to authenticate against a Debian repository for two hours
    sudo --preserve-env=GITLAB_TOKEN,GITLAB_HOST glab artifact-registry login --apt --registry https://ar.example.c…

    # Configure Maven through a settings.xml passed to mvn with -s
    glab artifact-registry login --maven --registry https://ar.example.com --config-file ~/.m2/ci-settings.xml

  FLAGS

    --apt               Configure apt to authenticate against a Debian repository. Linux only. Writes /etc/apt/auth.conf.d/{repository}.conf and /etc/apt/keyrings/{repository}.asc, so run it as root.
    --config-file       File to write (Maven/sbt only). Defaults to ~/.m2/settings.xml for --maven and the sbt 1.x and 2.x global bases for --sbt, where it replaces every file --sbt writes.
    --dnf               Configure dnf for an RPM repository. Writes under /etc/yum.repos.d, /etc/dnf/vars, /etc/pki/rpm-gpg, and, for its refresh timer, /etc/systemd/system, so it needs root.
    --docker            Configure Docker to authenticate against the registry. Writes to $DOCKER_CONFIG, or ~/.docker when it is unset.
    --duration          How long the exchanged token should remain valid. Ignored for --docker and --dnf. (15m0s)
    --go                Configure Go to authenticate against the registry. Writes to $NETRC, or ~/.netrc when it is unset (an existing ~/_netrc on Windows).
    --gradle            Configure Gradle to authenticate against the registry. Writes to ~/.gradle/gradle.properties.
    -h --help           Show help for this command.
    --hostname          Gitlab hostname to request the token from. Defaults to the configured GitLab instance.
    --key-fingerprint   Fingerprint of a repository signing key to trust (apt only). Repeat for each selected key. Skips reading the fingerprints from the Artifact Registry API, which needs read_repository.
    --maven             Configure Maven to authenticate against the registry. Writes to ~/.m2/settings.xml.
    --no-refresh-timer  With --dnf, do not install the systemd timer that refreshes the token, and remove one an earlier login installed.
    --npm               Configure npm to authenticate against the registry. Writes to ~/.npmrc.
    --registry          Registry to authenticate against. For --docker, a bare hostname; for --dnf, the repository URL; for others, typically a URL.
    --registry-alias    Alias/Id to register the registry under (Maven/Gradle only). Defaults to a name derived from --registry.
    --sbt               Configure sbt to authenticate against the registry. Writes credentials.sbt to the sbt 1.x and 2.x global bases.
    --yarn              Configure Yarn 2 or later to authenticate against the registry. Writes to ~/.yarnrc.yml. For Yarn 1, use --npm.

  ENVIRONMENT VARIABLES

    DOCKER_CONFIG: the directory holding Docker's config.json, written by --docker. Defaults to ~/.docker.
    GRADLE_USER_HOME: the directory holding gradle.properties, written by --gradle. Defaults to ~/.gradle.
    npm_config_userconfig: the .npmrc written by --npm. Defaults to ~/.npmrc.
    SBT_CONFIG_HOME: the sbt 2.x global base; --sbt writes 2/credentials.sbt in it. Defaults to $XDG_CONFIG_HOME/sbt, else ~/.config/sbt. On Windows, the sbt.bat of sbt 2.x overrides it with %LOCALAPPDATA%\sbt. --sbt skips a blank or relative value of this variable and the next two.
    XDG_CONFIG_HOME: used by --sbt for the sbt 2.x base when SBT_CONFIG_HOME is unset. Not read on Windows.
    LOCALAPPDATA: on Windows, used by --sbt in place of XDG_CONFIG_HOME, and for the base the sbt.bat of sbt 2.x passes.
    NETRC: the file written by --go. Defaults to ~/.netrc, or on Windows an existing ~/_netrc.
    GLAB_CONFIG_DIR: the configuration directory the --dnf refresh timer reads. --dnf writes the one in effect at login into the timer's service.

```

## glab ar get-token

<!-- help-capture: 97b6c4d83:79ba8179b70f -->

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

## glab ar status

<!-- help-capture: 97b6c4d83:589d601a225b -->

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

