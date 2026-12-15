# glab artifact-central command reference

Retained binary help fences are historical, unchanged, and retain their original provenance. New v1.140.0 behavior below is source-backed authored guidance, not a new capture.

## Docker helper job-token reuse (glab v1.140.0+)

For a registry mapped by global `artifact_central_domains`, the helper now reuses an eligible `ARTIFACT_CENTRAL_TOKEN` or the login cache for that registry and `CI_JOB_ID`, restricted to the `CI_SERVER_URL` instance. Attributed tokens win over unattributed ones; the environment wins ties. Cached tokens must remain valid beyond one minute. An exported token's decoded attribution is not signature verification; protect the environment and cache as credentials and trust inputs.

Without a reusable token, non-strict mode exchanges stored host credentials, ignoring ordinary `GITLAB_TOKEN`/`GITLAB_ACCESS_TOKEN` overrides; it can fall through to container-registry credentials on ordinary errors. With strict attribution, a missing attributed token, invalid strict setting or relevant configuration failure stops without that fallback. `login --docker --require-build-attribution` governs login only. Set `ARTIFACT_CENTRAL_REQUIRE_BUILD_ATTRIBUTION=true` for the whole job to enforce attribution in the separate helper on every request; accepted values are `true`, `false`, or empty/unset. Dnf still rejects required attribution.

Docker login with an ID token writes the acquired token (including permitted fallback results) to `~/.cache/glab-cli/artifact-registry-tokens`, ignoring `XDG_CACHE_HOME`: new directory 0700, temporary JSON 0600, then rename. Strict cache failure is fatal; non-strict failure warns and proceeds without guaranteed attribution. Exported-token acquisition does not populate that cache; a login without ID presentation deletes the earlier job entry, warning on failure because the helper may reuse it. Helper-install failure attempts cache cleanup but can leave Docker config/shim/global mapping writes. Explicit ID-path `--duration` must round to more than a minute; shorter than the job timeout warns. The default follows positive whole-second `CI_JOB_TIMEOUT` capped at 12 hours. Reuse does not refresh an in-flight pull/push: it can fail when its token expires.

Before login, approve the trusted helper executable/shim and PATH resolution, `${DOCKER_CONFIG:-$HOME/.docker}/config.json`, the job cache and effective glab `config.yml`. Nonempty `GLAB_CONFIG_DIR` overrides an existing legacy config and XDG locations; otherwise the existing legacy file wins, then the platform XDG user directory. Verify symlink targets, ownership and writable ancestors, including shared runner homes. Cache cleanup and restrictive creation modes are not a general no-follow trust guarantee. Keep cache/config out of job artifacts; never invoke the helper to inspect credentials. Docker receives the secret through its credential protocol (`__token__` username), not a recommended argv handoff. Do not expand tokens or proxy passwords into shell arguments; keep tracing and HTTP debug disabled.


Source (glab v1.140.0): [artifact_central.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/auth/docker/artifact_central.go), [helper.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/auth/docker/helper.go), [docker.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/artifactcentral/login/docker.go), [login.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/artifactcentral/login/login.go), [tokencache.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/api/artifactcentral/tokencache.go), [idtoken.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/api/artifactcentral/idtoken.go), [config_file.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/config/config_file.go).


The retained help fences below are historical and unchanged; v1.139.0 behavior is described in authored source-backed sections.

## Artifact Central naming and migration (glab v1.139.0+)

The canonical command is `glab artifact-central`, alias `glab ac`. This installed skill keeps the stable `glab-artifact-registry` package name so existing selective installations and links still resolve. It covers Artifact Central, including publishing. `glab artifact-registry` and `glab ar` still dispatch the same subcommands, but are hidden, deprecated and warn; their entire tree is excluded from MCP. Existing printed/installed units do not rewrite themselves. Newly printed apt units and newly installed dnf refresh units use `artifact-central login`, even when login was invoked through a legacy alias. [source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/artifactcentral/login/dnf_timer.go); [source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/artifactcentral/login/apt_systemd.go). For older versions, use `glab artifact-registry` or `glab ar` with the feature minima below. The rename does not add `publish` to older releases.

The per-host key is now `artifact_central_domains`. `config get/set artifact_registry_domains` errors with the replacement; the old key does not select credentials. Generic config lookup recognizes the first nonempty `GLAB_ARTIFACT_CENTRAL_DOMAINS`, then `ARTIFACT_CENTRAL_DOMAINS`; the Docker helper intentionally reads domain mappings from the global file only, not those environment variables. Old `*_ARTIFACT_REGISTRY_DOMAINS` variables are not aliases. Reapprove login against the original host to write the new mapping; a warning about an old mapping is not a migration. Preserve the wire audience `gitlab-artifact-registry` and cache directory `artifact-registry-tokens`: neither is renamed. Historical help below is retained unchanged and is not current help.

Source: [artifactcentral.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/artifactcentral/artifactcentral.go), [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/schema.go), [known_keys.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/known_keys.go), [artifact_central.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/auth/docker/artifact_central.go), [artifactcentral.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/api/artifactcentral/artifactcentral.go), [tokencache.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/api/artifactcentral/tokencache.go).

Before Docker login, approve the helper executable destination, `${DOCKER_CONFIG:-$HOME/.docker}/config.json`, the job cache if applicable, and the effective glab global `config.yml`. Nonempty `GLAB_CONFIG_DIR` wins; otherwise an existing legacy `~/.config/glab-cli/config.yml` wins over the platform XDG user location. Reads can use system XDG defaults while writes still go to the user location. Resolve `glab config path --dir` and allow sibling temporary-file replacement; never assume the printed default is the actual credential file. [source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/config/config_file.go); [source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/artifactcentral/login/docker.go).

## Publish a committed Go module (glab v1.139.0+)

`publish --go --registry <https-url> --version <canonical-version> [directory]` is an experimental remote upload requiring GitLab EE 19.4+. Approve the exact Git commit, module, version, repository URL, exchange identity and remote write before execution. There is no dry-run flag. A non-secret invocation after approval is:

```bash
glab artifact-central publish --go --registry https://ar.example.com/acme/go/modules --version v1.2.0 --revision v1.2.0 ./module
```

The directory must be in Git. `--revision` defaults to `HEAD`; the archive includes committed content only, excluding untracked/ignored files, uncommitted changes, nested modules and vendored packages. It ignores `export-ignore`/`export-subst`, and a module subdirectory without its own LICENSE gets the repository-root LICENSE. A dirty HEAD warning does not prevent publication. The committed `go.mod` supplies the module path; `--module` must match, or supplies the name only for a root module without `go.mod`. Subdirectory and `/vN` modules require committed `go.mod`; ambiguous `/vN` layouts, incompatible major versions and `+incompatible` with a `go.mod` fail. Versions must be canonical semantic versions, never pseudo-versions. Git attribute conversion that changes the archived `go.mod` is rejected.

Acquisition prefers an eligible exported `ARTIFACT_CENTRAL_TOKEN`, then the CI ID-token path with permitted fallback, then ordinary credentials. Strict attribution follows `--require-build-attribution` / `ARTIFACT_CENTRAL_REQUIRE_BUILD_ATTRIBUTION=true`. Unlike login/get-token's job-timeout default, publish explicitly requests 15 minutes for its single upload; an exported token retains its actual lifetime. `--hostname` selects the exchange instance; the registry is a distinct destination. The upload client has no ambient GitLab authentication, forces verified TLS, retains configured proxy/CA/client certificate and uses the shared method-preserving redirect policy (not a blanket no-redirect guarantee). It sends Basic authentication in the request, never requiring a token in argv.

PUT targets `<registry>/<escaped-module>/@v/<escaped-version>.zip`. A 201 publishes, a 200 accepts identical existing content; 409 means immutable-version conflict and requires a new version. Success prints two verified `go.sum` lines on stdout and status on stderr. Missing/unreadable/mismatched returned hashes fail **after the registry may have stored the version**; do not treat failure as rollback or retry with changed content. Review output before updating `go.sum`.

Source: [source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/api/client.go), [source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/api/redirect.go), [publish.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/artifactcentral/publish/publish.go).

## Earlier Docker cache behavior

In v1.139.0 only login cache writes/deletes were active and Docker strict attribution was rejected. With v1.140.0+, use the job-token reuse and strict-mode guidance above. Earlier captures retain their historical bytes and limitations.

## Credential-path HTTP diagnostics

With glab v1.137.0+, HTTP debug output is passed explicitly from the command factory into login, Artifact Central token exchange, apt signing-key and Docker credential-helper clients, including refresh requests. `GLAB_DEBUG_HTTP` still selects CLI stderr diagnostics; the refactor adds no stronger redaction or permission to log secrets. Keep it disabled during token issuance and protected handoffs. Existing identity precedence, verified apt key transport, credential persistence and actual apt/dnf writes versus printed recipes remain unchanged.

Source: [login.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/artifactregistry/login/login.go), [docker.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/auth/docker/docker.go), [factory.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/cmdutils/factory.go).


## CI exported tokens and build attribution

From glab v1.136.0, `get-token` and non-Docker/non-dnf logins prefer usable `ARTIFACT_CENTRAL_TOKEN`, then exchange `ARTIFACT_CENTRAL_ID_TOKEN`, then on eligible ID-exchange failure warn and exchange `CI_JOB_TOKEN` without build attribution. Without an ID token, or when its endpoint cannot be used, non-strict mode uses the legacy credential client; it is not an unconditional CI_JOB_TOKEN path. In v1.135.0 this helper existed internally but these commands did not call it. Docker joins acquisition in v1.139.0 and gains helper reuse/strict attribution in v1.140.0 as described above; dnf does not.

`--require-build-attribution` or `ARTIFACT_CENTRAL_REQUIRE_BUILD_ATTRIBUTION=true` fails instead of using an unattributed token. The environment accepts only `true`, `false` or unset/empty; a true environment value cannot be disabled with the flag. Strict mode skips an unattributed exported token and requires an ID token instead. An HTTP 409 organization conflict does not fall back; cancellation also stops the exchange. Dnf rejects strict attribution; Docker rejected it through v1.139.0, but v1.140.0+ supports it with the separate login/helper enforcement described above.

The default host becomes the host in `CI_SERVER_URL` when either Artifact Central token variable is set. Endpoint validation includes host, port and subfolder; the bare ID-exchange client reads/sends no ordinary GitLab token and rejects cross-host redirects, but inherits configured proxy, client-certificate, custom-header and TLS-verification settings. It does not force HTTPS or override `skip_tls_verify`; a matching HTTP `CI_SERVER_URL` can be used. Endpoint agreement is not transport trust: require approved, verified HTTPS and CA/proxy configuration before presenting credentials. `CI_SERVER_TLS_CA_FILE` is used only when no host `ca_cert` is configured. ID-token presentation must match the CI server's scheme too; do not retarget a secret by changing API settings. Declare the ID token with audience `$CI_SERVER_URL/api/v4/token_exchange` and target audience `gitlab-artifact-registry` in an independently approved CI job. The server rejects ID tokens older than 15 minutes, so exchange early.

Exported tokens are reused as-is, without an exchange request; `--duration` cannot extend their lifetime. Visible non-space ASCII is required, malformed JWS claims and expiry within one minute are skipped, and opaque tokens can have unknown expiry and no attribution. JWS claims are decoded without signature verification: a non-null `gitlab.job` claim is not independently verified provenance. JSON output remains secret even when it includes `build_attribution`; unknown expiry is omitted. With an ID token, the default requested lifetime uses positive whole-second `CI_JOB_TIMEOUT`, capped at 12 hours (missing/invalid/zero uses 12 hours); an explicit duration overrides it. Legacy acquisition defaults to 15 minutes. Refresh static files according to the actual token expiry, not an assumed requested duration.

Source: [transport construction](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/api/client.go), [idtoken.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/api/artifactregistry/idtoken.go), [gettoken.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/artifactregistry/gettoken/gettoken.go), [login.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/artifactregistry/login/login.go).


## GOAUTH and CI token acquisition

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

`go-auth --registry <https-url>` (under `glab artifact-registry` / `glab ar` in v1.136.0–v1.138.0, `glab artifact-central` / `glab ac` in v1.139.0+) is an experimental GOAUTH helper for Go 1.24+ and GitLab EE 19.4+. It exchanges a 15-minute token on the initial invocation and after a same-host HTTP 401 supplied by Go on stdin. Other statuses, including 404, and URLs on another host/port produce no credential and no exchange. Its stdout is a secret Authorization header in GOAUTH format, scoped to the entire registry host/port rather than the repository path. Do not invoke it as a diagnostic or log its output. It writes no registry credential file and sends no command telemetry, update check or Minder setup offer; this is not a no-network operation or a promise that normal OAuth refresh cannot update glab credentials.

For an approved Go process, choose the command for its installed glab version:

- v1.136.0–v1.138.0: `GOAUTH='glab artifact-registry go-auth --registry https://ar.example.com/acme/go/modules'`
- v1.139.0+: `GOAUTH='glab artifact-central go-auth --registry https://ar.example.com/acme/go/modules'`

Include `netrc;` before the command to retain Go's default netrc authentication. Approve the trusted glab executable on Go's PATH, exchange host, registry host/port and all same-host consumers. Configure `GOPROXY` and private-module settings separately, preserving public checksum verification. Unlike `login --go`, this helper has no duration or build-attribution flag and still uses the ordinary exchange client, not the CI ID-token acquisition helper.

From v1.136.0 through v1.138.0, `get-token` and login modes other than Docker/dnf use the CI acquisition path described above. Docker/dnf reject required build attribution, and `status` and GOAUTH do not adopt that path. The job cache had no production callers through v1.138.0.

In v1.139.0, approval for `login --docker` must explicitly cover automatic credential changes in `~/.cache/glab-cli/artifact-registry-tokens`. With `CI_JOB_ID`, login attempts to cache the result after ID-token presentation or remove an earlier entry if no ID token was presented. The Docker helper still does not read the cache. Login approval does not authorize separate inspection or manual changes.

Source: [goauth.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/artifactregistry/goauth/goauth.go), [telemetry.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/cmd/glab/telemetry.go), [tokencache.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/api/artifactregistry/tokencache.go), [gettoken.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/artifactregistry/gettoken/gettoken.go), [login.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/artifactregistry/login/login.go).


Historical complete help: [v1.135.0 captures](help-97b6c4d83.md). Older help fences below are historical; their bytes and normalization are retained.

## Gradle and npm credential destinations

`login --gradle` writes `${GRADLE_USER_HOME:-$HOME/.gradle}/gradle.properties`. `login --npm` writes the first nonempty `npm_config_userconfig`, then `NPM_CONFIG_USERCONFIG`, otherwise `~/.npmrc`. Review and approve the effective destination before writing a static token, not just the default path shown in historical help. Keep credentials outside repositories and logs; if the consuming npm command uses `--userconfig`, select that same file for glab through the environment override. `--config-file` is for Maven/sbt, not Gradle/npm.

Source: [gradle.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/gradle.go), [npm.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/npm.go).

## Go authentication

Requires glab v1.135.0 or later. `login --go` accepts an HTTPS registry URL and writes a static token to `NETRC` when nonempty, otherwise `~/.netrc`; on Windows an existing `~/_netrc` wins over `~/.netrc`. This matches Go 1.24+ path selection; Go 1.23 and older on Windows read only `_netrc`. Approve the exact file and credential destination before login. The entry uses login `glab` and the URL's host including its port, as typed; paths do not scope netrc credentials. Other repositories on that same host/port can receive the credential.

Glab prepends the matching machine entry and removes the old matching credential pairs using Go's netrc parsing rules; other machines, defaults and macro bodies are retained. The file is written owner-only (`0600`), atomically on POSIX; Windows writes can be observed partially, and concurrent logins can overwrite each other's changes. Check symlinks, parent-directory access and every consumer of the selected netrc privately. Glab does not set `GOPROXY`, `GONOPROXY`, `GOPRIVATE`, `GONOSUMDB` or `GOAUTH`; approve those independently and preserve checksum verification. `GOAUTH=off` or a custom authentication flow can prevent netrc use. Refresh before the actual token expires; legacy exchange defaults to 15 minutes, maximum 12 hours, while v1.136.0+ CI acquisition follows the rules in this document. `--registry-alias` does not apply; `--config-file` is for Maven/sbt, not Go.

Source: [netrc.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/netrc.go), [linefile.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/linefile.go), [login.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/login.go).

## Linux apt and dnf login

The modes require glab v1.134.0+; checked apt key installation and dnf timer behavior below require v1.135.0+. These are source-backed summaries. Earlier captured help retains its original version and normalization; use the current reference for discovery.

Both modes require Linux and root access. Approve the host, credential exchange, exact files, package trust and any service persistence before an operator runs login. Root has a separate credential context; do not copy tokens into argv, logs, repositories or reports.

### Apt credential and checked signing keys

`--apt` writes `/etc/apt/auth.conf.d/{repository}.conf` with mode `0600`, then downloads `key.asc` over verified TLS and installs checked public keys in `/etc/apt/keyrings/{repository}.asc` (world-readable for `_apt`). It checks every armored key against exactly the repository-selected fingerprints from the Artifact Central API. That lookup needs `read_repository`; alternatively apt-only repeatable `--key-fingerprint` supplies independently verified 40-hex-character fingerprints (case/spaces normalized). Pins must name every served key, including both keys during rotation, and must be updated in any approved refresh configuration. Without pins a mismatch retries once for rotation. No redirects are followed. The registry client forces TLS verification while retaining configured proxy, CA and client certificate settings; the GitLab token-exchange client remains a separate transport.

The credential is written before key validation. A failed key check leaves the existing keyring unchanged and succeeds with a warning if that path exists; without it the command fails after writing the credential. Success therefore does not prove a fresh key was accepted. Review diagnostics and the intended trust roots. Glab prints the `.sources` entry on a terminal but does not install it; the operator chooses suite/component and approves `Signed-By`. The older printed `curl --user` token-expansion recipe is no longer part of current setup; do not reuse it from historical help because it exposes the expanded token in process arguments.

Apt still only prints systemd service/timer text; login does not install or enable it. The printed timer runs every third of `--duration` and after resume, retries after 30 seconds, and permits at most five starts per interval; restart of oneshot services requires systemd 244+. It carries selected fingerprints, `GLAB_CONFIG_DIR` and the resolved host. It cannot inherit the interactive environment token or unlocked user keyring. Review any separately protected `EnvironmentFile` or root credential provisioning; do not adopt plaintext storage automatically. The root service trusts the executable, config and `custom_headers` commands, including symlink targets and writable ancestors. Apt's warnings do not establish path safety: independently verify root-only write access before approving units. Names are repository-only, so another namespace/host with the same name collides with auth, keyring, sources and service names.

### Dnf credential, trust and installed refresh timer

`--dnf` needs `/etc/yum.repos.d`. It writes `{repository}.repo`, a root-only token in `/etc/dnf/vars/artoken_{host}_{handle}`, and public keys in `/etc/pki/rpm-gpg/RPM-GPG-KEY-glab-{repository}`. It uses stored credentials rather than ordinary environment-token overrides, always requests 12 hours and warns that `--duration` is ignored. Non-root dnf cannot read the token; RHEL 8 `microdnf` does not read this variable file.

On a systemd-booted host, login also writes `glab-dnf-{repository}.service` and `.timer` under `/etc/systemd/system`, reloads systemd, enables/starts the timer and starts the refresh service once. The timer runs every four hours with up to 15 minutes randomized delay and persistent catch-up after downtime; refresh times out after five minutes. The root service pins the glab executable, `GLAB_CONFIG_DIR` and `GITLAB_HOST`; it does not inherit shell proxy/CA variables. Use approved `proxy` and `ca_cert` configuration for its route/trust. A failed initial refresh fails login, but the timer may already be enabled and repository/key/token files may already be written. Diagnose the actual state rather than interpreting the outer error as rollback.

Timer preflight rejects non-root-owned or group/other-writable executable/config paths and ancestors, including sticky directories. It resolves config directory and `config.yml`/`aliases.yml` symlinks and checks both named and resolved paths; Linux supplies the resolved executable path. These checks concern those paths, not every executable or resource referenced by config. Approve `custom_headers` command execution, external CA/client-key paths and protected root credential access independently. Keep the pinned executable/config in place; a warning or successful preflight is not a comprehensive security assessment.

`--no-refresh-timer` is dnf-only in effect: it skips new installation and stops/deletes existing glab units after configuring the repository. That is a persistence change, not a dry run. A host without systemd gets a warning and no timer; refresh the static token before expiry. Hidden `--refresh` is the service's dnf-only operation: it requires an existing repo file, refreshes the token first, and updates checked keys without rewriting administrator edits to `.repo`. Key failure retains old keys but returns an error after token renewal. Normal login refuses unmanaged or differently targeted repo files; refresh only checks existence.

Dnf rejects `skip_tls_verify`, refuses registry redirects, validates exactly the API-selected signing keys and retries a mismatch once. Initial key mismatch writes no files; later filesystem/service failures can leave partial state. Generated repos set `repo_gpgcheck=1` but `gpgcheck=0`: repository metadata is verified, not individual RPM signatures. Review that model without weakening existing checks. Repository-only key/unit names and normalized token-file names can collide; inspect destinations before approving writes.

Source: [apt.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/apt.go), [apt_keyring.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/apt_keyring.go), [apt_systemd.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/apt_systemd.go), [dnf.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/dnf.go), [dnf_timer.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/artifactregistry/login/dnf_timer.go), [client.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/api/client.go).

> **Help provenance — capture key `9b430a11f`:** official macOS arm64 glab v1.130.0; source commit `9b430a11f95ec78d87f19be071d1c381d8803630`; binary archive SHA-256 `5791b652e774e4eca85afba1ebfd9db8498138c3311e0ed0a39d19590311f232`. Adjacent `9b430a11f` markers preserve complete binary stdout except trailing spaces/tabs, including Fang headings and original product spelling. Existing legacy product-spelling normalization remains separately scoped; it is not byte-exact.

> Historical capture key `685c1cbd7`: checksum-verified macOS arm64 binary, source commit `685c1cbd74c882e0c93d7011657adde811582ed7`; archive SHA-256 `e77f5756c3c8d9ffeaef0bf234533f395680ab9f128a75cec4c1bd7a1049788c`. Only fences marked `685c1cbd7` use this capture. Normalization removes trailing spaces/tabs only; indentation, blank lines, wrapping, truncation, and product spelling (including `Gitlab`) are preserved. Other fences retain their individual prior provenance.

> Older capture notes below apply only to fences without the `685c1cbd7` marker.

> Unmarked blocks retain the checksum-verified glab v1.115.0 macOS arm64 capture, with terminal padding/trailing whitespace removed and renderer `Gitlab` normalized to `GitLab`; those blocks are not byte-for-byte output. The refreshed parent and `login` blocks preserve renderer spelling verbatim.

## Historical artifact-registry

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

For this historical capture, the then-current `glab ar` alias emitted the same help surface. It is not a capture of current `glab ac` help; use the source-backed Artifact Central summary above for the current command and additional subcommands.

## Historical artifact-registry get-token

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

## Historical artifact-registry login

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

## Historical artifact-registry status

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
