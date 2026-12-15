---
name: glab-dependency-firewall
description: Check package URLs against GitLab Dependency Firewall, run supported package managers through it, and inspect local firewall activity with glab. Use when checking an npm, PyPI, Maven, RubyGems, NuGet, Cargo, or Go PURL; enforcing dependency policy for supported package-manager wrappers; configuring an explicitly approved CI job proxy; summarizing CI logs; or troubleshooting Dependency Firewall exit codes. Triggers on dependency firewall, glab df, glab dependency-firewall, package URL, PURL, package policy, ci-summary, blocked package, flagged package.
---

# glab dependency-firewall

## Package-manager job scope, trust and pauses (glab v1.140.0+)

`job-proxy start` now defaults to `--scope package-managers`; `--scope job` restores whole-job HTTP(S) proxy exports. An explicit flag overrides nonempty `GLAB_DF_JOB_PROXY_SCOPE`; otherwise that variable selects either exact value. Invalid scope/flags/arguments print `false` and fail so evaluating startup output cannot silently succeed. Startup still launches a daemon and writes trust/configuration before shell evaluation; obtain approval for those effects and review emitted exports before applying them.

The default moves uppercase/lowercase HTTP(S) proxy variables plus `SSL_CERT_FILE`, `CURL_CA_BUNDLE`, `REQUESTS_CA_BUNDLE` into PATH wrappers. It does not unset the runner's inherited variables. Manager-specific proxy/trust variables remain in the job, as do expanded `NO_PROXY`/`no_proxy` exclusions for GitLab, loopback and supported Docker daemon hosts. Thus even runner-proxied non-package requests to these hosts can become direct. This is routing convenience, not an isolation or egress boundary.

| Default package-manager scope | Effective coverage |
| --- | --- |
| npm, Yarn, pip, Cargo, Maven | Keep their own routing variables/settings and existing upstream selection. Axios can also follow npm proxy variables. |
| `bundle`, `bundler`, `gem`, `uv`, `uvx`, `twine`, `poetry`, `pipenv`, `dotnet` | Generated wrappers export generic proxy/CA variables then execute the next same-name executable on PATH. |
| `bundle exec`/abbreviations/`console`, `uv run`, Poetry/Pipenv `run`/`shell`, dotnet `run`/`test`/`watch`/`exec`/`vstest`/DLL | Wrappers omit injected generic variables; implicit dependency installs can bypass checks. Run approved `bundle install`, `uv sync` or `dotnet restore` first. |
| curl/wget, unwrapped tools such as pdm, `pip --isolated`, full executable paths, binstubs, Python module calls, later PATH shims/virtualenvs | Can bypass default inspection. Use separately approved `--scope job` when broader routing is required; bypass exclusions/protocol limits still apply. |

Wrappers exist even when the real manager is absent, so `command -v`/`which` can incorrectly satisfy an install-if-missing check. Runtime paths are absolute and cross-user traversable: fresh state directories use 0711, pinned directories and newly created ancestors gain traversal while preserving other bits, wrappers use 0755 and shared CA files 0644 even with restrictive umask. Existing permissions are not tightened. Inspect pinned paths, symlinks, writable ancestors and the next PATH executable before elevated startup; wrapper execution can still run project code. Stop/cleanup retains the same state path and does not imply all trust changes were undone.

The daemon now extends registry trust with the job's original bundle paths, including `REQUESTS_CA_BUNDLE`, `SSL_CERT_FILE`, `PIP_CERT`, `NODE_EXTRA_CA_CERTS`, `CURL_CA_BUNDLE`, `GIT_SSL_CAINFO`, `CARGO_HTTP_CAINFO` and `BUNDLE_SSL_CA_CERT`, alongside system roots, configured `ca_cert` and supported JVM truststores. This extends outbound registry trust as well as the merged client bundle; it does not disable verification. Unusable files can warn/debug and leave fallback trust. Per-command registry trust still uses the existing union of manager CA variables (including TWINE_CERT, npm/Yarn CA-file variables) and manager-specific anchors; the new CURL_CA_BUNDLE/GIT_SSL_CAINFO addition is through the job-only caller-bundle path.

Manager upstream selectors feed the session groups and cloned transports; absent manager overrides preserve the default transport's environment proxy fallback (`HTTPS_PROXY`, `HTTP_PROXY`, and `NO_PROXY`), while explicit direct/empty settings can differ. The daemon inherits original environment before replacement exports. API `GLAB_PROXY`/host proxy selection remains distinct from package-manager routing. Never infer direct connections from a selector returning no override, or expand proxy credentials into argv.

Rate-limit waiting now reserves `AttemptTimeout` for the eventual call, returning a rate-limit/unreachable result when the pause or probe would consume it; caller cancellation/deadline remains distinct. Checks retain the [six-minute total deadline](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/policy/policy.go) (`AttemptTimeout` of 60 seconds plus a five-minute rate-limit-wait budget) and project unreachable fallback, not a new unconditional allow. Per-command runs and the daemon record deduplicated `rateLimitPauses` (start, rounded seconds, optional limit name) in `.gitlab/df/ci-log.json`; `ci-summary` merges logs and reports pause count/total on stderr even with no package entries. A pause alone does not fail the job: blocked verdicts still do. An allow fallback means a download proceeded without a policy check.


Source (glab v1.140.0): [start.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/df/jobproxy/start/start.go), [wrappers.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/session/wrappers.go), [statedir.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/session/statedir.go), [env.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/session/env.go), [serve.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/session/serve.go), [groups.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/session/groups.go), [upstreamtrust.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/pm/upstreamtrust.go), [upstream.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/pm/upstream.go), [proxy.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/proxy/proxy.go), [ratelimit.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/policy/ratelimit.go), [pm.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/pm/pm.go), [cilog.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/cilog/cilog.go), [cisummary.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/df/cisummary/cisummary.go).


## Job routing and policy checks (glab v1.139.0+)

Maven now has a separate job-proxy listener when its own upstream selection differs from the default; generated global `-gs` settings name that listener. Selection reads user settings and the global settings of `mvn` on PATH, with protocol and `nonProxyHosts` fallbacks. An active user HTTPS proxy can bypass the firewall for HTTPS repositories; a user HTTP proxy bypasses plain HTTP, while HTTPS can still reach the firewall and use Maven's selected HTTPS proxy or HTTP fallback. If user proxies cover all HTTPS hosts, the dedicated listener is omitted. Missing/empty `<active>` defaults true; other values are active only for case-insensitive `true`. Warnings are advisory, not proof of coverage or path safety.

No manager-specific options means the caller retains its default outbound transport: environment `HTTPS_PROXY`/`HTTP_PROXY` and `NO_PROXY` can still apply. It does not mean direct-only networking. Trace generated routing, user overrides and the caller transport together. Maven/Gradle still preserve JVM trust through generated truststores; later user settings or JVM options can bypass/replace these. Job setup's Java routing remains best effort.

CONNECT classifies traffic before interception: HTTP/1.x is checked, TLS offering HTTP/1.1 (or no usable ALPN) is intercepted, while h2-only TLS, h2c/gRPC and other non-HTTP protocols relay unchanged through the selected upstream transport. Server-first protocols get a bounded initial wait. WebSocket upgrade is relayed after its opening request; other upgrades are suppressed to keep subsequent HTTP/1.1 checked. Ordinary non-package HTTP is forwarded; this is not an egress filter and does not cover every protocol. Root `/downloads/<name>.gem` and `/gems/<name>.gem` are recognized; a mirror prefix is accepted for `gems`, but not for `downloads`. The immediate parent must be the download directory; a nested file does not match.

A shared evaluation gate pauses checks after 429, uses Retry-After/reset guidance or jittered exponential backoff, and probes with one call before releasing the rest. Each attempt has up to 60 seconds within a six-minute check deadline (60 seconds plus five minutes for rate-limit waits). If the scheduled retry (including jitter) would fall after that deadline, the gate returns an unreachable error immediately. Only wrappers and the job proxy can use a valid project fallback; standalone `package` reports transport failure. Actual expiry of the check context blocks. The policy-summary fetch and daemon readiness use the shorter attempt timeout. Dropped connections (unexpected EOF/reset/broken pipe) can retry evaluation; an already processed request can duplicate audit/activity events even though the verdict is the same. Invalid certificates are not classified as unreachable. Existing explicit fallback policy and tracked-file rejection still apply; never turn this into an unconditional allow. These changes reach wrappers, job daemon and explicit package checks, not just the release-note command.

Source: [maven.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/pm/maven.go), [upstream.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/pm/upstream.go), [groups.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/session/groups.go), [jvmtrust.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/session/jvmtrust.go), [proxy.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/proxy/proxy.go), [tunnel.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/proxy/tunnel.go), [gemmatch.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/proxy/gemmatch.go), [rest.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/rest.go), [ratelimit.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/ratelimit.go), [summary.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/summary.go), [package.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/df/package/package.go).


Retained help captures below and in linked references are historical; their bytes and original provenance are unchanged. New behavior is described in source-backed prose.

Historical complete help: [v1.135.0 parent, subcommand and alias captures](references/help-97b6c4d83.md). Historical captures below retain their original provenance.

Check package URLs, run supported package managers through GitLab Dependency Firewall, and inspect recorded activity. This command group is beta. Confirm availability before relying on it in durable automation.

Historical captured help and immutable provenance: [command reference](references/help-206ebab4f.md). Older [command captures](references/commands.md) retain their original provenance and describe earlier interfaces.


## Docker daemon bypass and startup boundaries

Requires glab v1.138.0+ for automatic Docker daemon bypass. This source-backed summary leaves historical captured help/provenance unchanged; the existing startup and trust behavior below keeps its earlier compatibility minima.

`job-proxy start` (also `session start`, under `df`) adds the hostname from a trimmed `DOCKER_HOST` using `tcp://`, or a value without `://` interpreted as TCP, to both printed `NO_PROXY` and `no_proxy`. For example, `tcp://docker:2376` and `docker:2376` add `docker`; bracketed IPv6 yields its hostname without brackets/port. Unix sockets, named pipes, SSH and other schemes add nothing. Caller uppercase/lowercase exclusions, `CI_SERVER_HOST` and loopback entries remain merged and deduplicated. The exclusion is hostname-wide, with no port restriction: any tool honoring these exclusions can bypass inspection for traffic to that host on any port, not just Docker API traffic. A daemon hostname that also serves packages can therefore exempt those downloads. This lets the Docker CLI use the daemon's own CA/client-certificate protocol directly; it neither changes Docker credentials/TLS nor inspects that traffic. It is not a general egress restriction or a guarantee that daemon-side image pulls are inspected.

Before an approved startup, verify the effective project/host, `DOCKER_HOST`, caller `NO_PROXY` / `no_proxy` exclusions and protected credentials without printing secrets; reject unintended package-host exemptions. The detached daemon inherits the original environment, resolves the GitLab project/client and host configuration, and keeps original corporate proxy settings; printed exports affect the caller only when separately evaluated. Only the environment values for the `token`, `job_token` and `is_oauth2` configuration keys are restricted to trusted/default/configured hosts. TLS and proxy environment overrides (`GLAB_CA_CERT` / `CA_CERT`, `GLAB_CLIENT_CERT` / `CLIENT_CERT`, `GLAB_CLIENT_KEY` / `CLIENT_KEY`, `GLAB_CLIENT_CERT_PASSWORD` and `GLAB_PROXY`) are not host-scoped by that gate and can apply even to an unconfigured, non-default remote host; independently verify the resolved GitLab host and proxy before use. First-nonempty `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN`, `OAUTH_TOKEN` precede stored token/keyring selection; CI auto-login and ID-token handling retain their existing gates. CA selection checks `GLAB_CA_CERT`, then `CA_CERT`, before stored `ca_cert`; client certificate/key selection likewise checks `GLAB_CLIENT_CERT`/`CLIENT_CERT` and `GLAB_CLIENT_KEY`/`CLIENT_KEY`, with `GLAB_CLIENT_CERT_PASSWORD` before stored password. A fixed config path does not override these values. `GLAB_CONFIG_DIR` precedes XDG config locations. API proxy selection (`GLAB_PROXY`, stored host proxy, standard environment fallback) is separate from package-manager routing. Never expand token/proxy-password values into argv.

Startup itself creates/clears runtime state, truncates `daemon.log`, launches the daemon, attempts system CA installation and writes merged bundles and Maven/Gradle settings/truststores before printing exports. `GLAB_DF_JOB_PROXY_STATE_DIR` selects a caller path; otherwise a fresh temporary directory is created. Through v1.139.0, creation requests 0700. With v1.140.0+, state directories gain cross-user traversal (fresh directories 0711), and generated wrapper/CA files are shared as described above. Existing unsafe permissions and symlink ancestors are not rejected. [Current state-directory source](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/dependencyfirewall/session/statedir.go). State/log/config writes and system anchor copying are not a general no-follow path-safety gate. Before any approved root invocation, review ownership, existing files, symlink targets and writable ancestors of state, trust, configuration and log destinations, plus PATH-selected trust-store tools. Best-effort system/JVM trust can warn and leave partial setup; failure after daemon launch can leave a process and trust changes. Retain the same state path for separately approved stop/cleanup and verify persistent-runner cleanup. These are existing operation requirements, not new runtime protections supplied by this documentation.

Source: [start.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/df/jobproxy/start/start.go), [serve.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/df/jobproxy/serve/serve.go), [env.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/dependencyfirewall/session/env.go), [statedir.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/dependencyfirewall/session/statedir.go), [jvmtrust.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/dependencyfirewall/session/jvmtrust.go), [schema.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/config/schema.go), [config.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/config/config.go), [config_file.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/config/config_file.go).


## Manager-specific job-proxy routing

Requires glab v1.137.0+. The job daemon resolves npm, Yarn, pip and Cargo outbound proxy settings from the caller's original environment and supported user/global configuration before start prints replacement exports. Project proxy files are ignored. Separate loopback listeners share the inspection CA, matcher, policy checks and verdicts while cloning upstream transports (including HTTPS-proxy client-certificate handling); there is no new isolation boundary.

| Job routing family | Upstream selection and fallback |
| --- | --- |
| `npm_config_*` | npm settings; shared by npm, pnpm, node-gyp under npm and Yarn Classic's npm fallback. |
| `yarn_*` | Yarn settings; if normal resolution finds none, try Berry `httpsProxy` in `~/.yarnrc.yml` for jobs that run a subdirectory's Yarn 2+. This fallback preserves `NO_PROXY` and is disabled by any case-insensitive `YARN_HTTPS_PROXY` environment entry, even empty. |
| `PIP_PROXY` | pip settings as for `install`, including `[install]` over `[global]`; this is not selection for each actual later subcommand. |
| `CARGO_HTTP_PROXY` | Cargo environment/user configuration and supported Git proxy fallback. |
| Maven generated `-gs` settings (v1.139.0+) | Supported user/global Maven proxies can select a dedicated job listener; inspect active proxies and `nonProxyHosts` because user settings can bypass inspection. See [current routing source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/session/groups.go). |

A route equivalent to the original environment needs no separate listener. Absent overrides keep the default transport: `HTTPS_PROXY`, `HTTP_PROXY` (plain HTTP can fall back to HTTPS proxy outside CGI), and `NO_PROXY`; absence is not direct routing. A manager's explicit empty/direct setting is distinct and can override that fallback. Settings read/parse failures warn and use the default listener so unrelated managers can continue; listener-start failures fail startup. Supported manager exclusions still apply. Through glab v1.138.0, Maven/Gradle retain the default job listener. With v1.139.0+, Maven can use its own listener selected from supported user/global settings; Gradle retains the default listener. Job discovery uses the Maven distribution on PATH, not each later wrapper's distribution. See the current [job-routing source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/session/groups.go).

`start` clears stale listener/notice state, launches the daemon, installs the inspection CA into system trust and writes trust/configuration files; it then prints shell exports. Printing does not set the caller shell: only the separately approved shell evaluation applies them. `listeners.json` and `notices.txt` precede the readiness address file; manager-routing notices also appear on start's stderr, while existing JVM trust-import diagnostics can remain daemon-log-only. Startup failure can leave a daemon or trust/configuration changes, so verify cleanup. Root/system trust, executable paths and writable ancestors require the same explicit scope as before. Do not expand proxy passwords into argv or treat untrusted project files as approved user/global proxy configuration.

Source: [groups.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/dependencyfirewall/session/groups.go), [serve.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/dependencyfirewall/session/serve.go), [env.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/dependencyfirewall/session/env.go), [upstream.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/dependencyfirewall/pm/upstream.go), [proxy.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/dependencyfirewall/proxy/proxy.go), [start.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/df/jobproxy/start/start.go).


## Build wrappers and isolated pip

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

`mvnw` aliases `maven`, and `gradlew` aliases `gradle`, under both `dependency-firewall` and `df`. These execute the current directory's `mvnw`/`gradlew` (Windows: `mvnw.cmd`/`gradlew.bat`), never PATH or a parent search. They run project code, not a sandbox: approve the script, symlink targets, build files, plugins, downloads and any publication. Help inspection should use `glab help df mvnw` or `glab help df gradlew`, not wrapper execution.

Maven wrappers require Maven 3.9+; recognizable older distribution pins fail before execution, but an unreadable/unrecognized pin is not a verified version check. Script-wrapper curl/wget downloads can be policy-checked as `org.apache.maven:apache-maven`; Java `maven-wrapper.jar` downloads bypass inspection. Gradle distribution downloads pass through the proxy but are not package-checked. Neither wrapper inspects already cached dependencies; prefer a separately approved disposable cache over deleting shared caches.

Gradle routing pins both HTTP/HTTPS proxy host/port and empty `http.nonProxyHosts` on its command line, overriding `gradle.properties`; supported caller proxy arguments are consumed for upstream selection. Do not assume every original argument reaches the child unchanged. With pip `--isolated`, glab replaces caller `--proxy`/`--cert` with its loopback proxy and merged CA path on argv, because pip ignores `PIP_PROXY`/`PIP_CERT` in that mode. Caller proxy secrets must still never be expanded into argv: consuming them later does not erase their exposure in the original glab process arguments. Use protected approved configuration instead.

Maven policy matching includes `.jar`, `.pom`, `.aar`, `.war`, `.ear`, `.zip`, `.tar.gz`, `.tgz`, `.exe`, `.klib`, `.nar`, `.hpi`, and `.jpi`, including timestamped snapshots; signatures/checksums remain excluded. npm registries on localhost are now checked. Human summaries use a boxed title and width-aware CI rendering; parsing should use supported structured data, not box characters. See the proxy/trust reference for actual outbound fallback and wrapper distribution selection.

Source: [maven.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/df/maven/maven.go), [gradle.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/df/gradle/gradle.go), [wrapper.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/dependencyfirewall/pm/wrapper.go), [mavenwrapper.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/dependencyfirewall/pm/mavenwrapper.go), [gradle.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/dependencyfirewall/pm/gradle.go), [pip.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/dependencyfirewall/pm/pip.go), [npm.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/dependencyfirewall/pm/npm.go), [mavenmatch.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/dependencyfirewall/proxy/mavenmatch.go), [summary.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/dependencyfirewall/summary/summary.go).

## Outage fallback and Maven alias

Requires glab v1.134.0 or later. This is a source-backed summary, not a new binary help capture. Historical help below or in references retains its original version and normalization.

Wrappers and the job proxy can apply the project's unexpired `allow` or `warn` unreachable fallback when GitLab cannot be reached. They fetch and store `.gitlab/df/policy-summary.json`; a stored summary is usable only for the matching host/project and only when Git confirms the file is untracked. The job needs `git` and a repository checkout; `GIT_STRATEGY: none` has no stored fallback. A separately approved CI cache can preserve this file through `cache:paths`. Never commit it, forge its contents, extend its expiry, or change policy to bypass a block.

Expiry is checked on every evaluation. Missing, expired, mismatched, unknown or block-valued summaries keep errors blocked. The implementation recognizes selected unreachable conditions, including HTTP 429 and most 5xx except 501, and some dial/temporary network errors. Authentication/TLS failures, DNS not-found, and canceled/expired contexts are not a general allow path. The separate 404/422 not-evaluating behavior still allows the project for the run; neither that nor an outage fallback proves a dependency passed policy. Standalone `package` does not load this fallback.

- v1.134.0–v1.138.0: the [60-second total evaluation deadline](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/dependencyfirewall/policy/policy.go) blocks on expiry.
- v1.139.0: each attempt has up to 60 seconds within a [six-minute total deadline](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/policy.go). A 429 wait (including jitter) that would exceed the remaining check time is [rejected immediately](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/ratelimit.go) as unreachable, so a valid `allow` or `warn` fallback can apply. The gate checks the remaining deadline, not a separate five-minute cutoff. If the [evaluation context has already expired](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/summary.go), including during a request, the check blocks instead.

`mvn` is an alias for `maven`, including `glab df mvn`. Use `glab help dependency-firewall mvn` or `glab help df mvn` to inspect it without launching Maven. Unknown firewall subcommands now fail instead of printing help with a successful exit; invoking the parent without a subcommand still prints help. Maven settings parsing joins multiline XML declarations before checking their encoding; this does not add arbitrary-encoding support or remove the settings fallback limitations.

Proxy clarification: verified against glab v1.134.0 source; this clarification does not raise the commands' earlier compatibility minima. This proxy is not an egress filter: out-of-scope traffic is forwarded and supported inspection does not constrain all reachable hosts. A missing manager-specific proxy selection leaves the caller's default registry transport in effect: HTTPS uses `HTTPS_PROXY`, HTTP uses `HTTP_PROXY` with HTTPS fallback when absent outside CGI, and `NO_PROXY` applies. An explicit manager direct-selection is different from no selection. Through v1.138.0 the job daemon uses the default registry transport for Maven. In v1.139.0 it can create a Maven-specific listener; user proxy bypass and default-transport fallbacks still apply as described above. [v1.139.0 source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/session/groups.go). GitLab API proxy/trust settings and Go's module fetcher remain separate. Review the actual configured destinations without printing proxy credentials.

Source: [summary.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/policy/summary.go), [cache.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/policy/cache.go), [pm.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/pm/pm.go), [serve.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/session/serve.go), [upstream.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/pm/upstream.go), [proxy.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/proxy/proxy.go), [mavensettings.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/pm/mavensettings.go), [df.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/df/df.go), [maven.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/df/maven/maven.go).

## Proxy arguments, trust, and policy failures

Requires glab v1.132.0 or later for the behavior in this section. This is a source-backed summary; retained help captures keep their original immutable version and are not v1.132.0 binary verification.

The firewall checks recognized package downloads/uploads and forwards other traffic; it is not an egress allowlist. Project resolution requires Git unless an explicit `GITLAB_REPO` supplies the project (in CI, the approved `CI_PROJECT_PATH`). Missing-Git diagnostics do not authorize installing tools or changing trust.

The pip wrapper consumes the last `--proxy` (including supported `--pr`…`--proxy` abbreviations and `=value` forms) as the inspection proxy's upstream and removes those options before running/logging pip's arguments. A nonempty value outranks `PIP_PROXY`/pip config and ignores general `NO_PROXY`; pip still connects through the inspection proxy. An empty value suppresses pip-specific proxy selection but leaves glab's default transport: HTTPS uses `HTTPS_PROXY`; HTTP uses `HTTP_PROXY`, falling back to `HTTPS_PROXY` outside CGI, with `NO_PROXY`. It does **not** force direct egress. This rewrite applies to pip, not pipenv or Poetry.

Temporary manager CA bundles include system roots, existing supported bundle files and the inspection CA. npm/pnpm pin both casings of `npm_config_cafile` and clear inherited inline `NPM_CONFIG_CA`; Yarn preserves environment-supplied CA files and redirects active Berry CA-file settings to the merged bundle. These npm/Yarn environment names are matched case-insensitively. Poetry sets both `PIP_CERT` and `REQUESTS_CA_BUNDLE`. Missing CA files can warn and be skipped; no TLS-verification bypass is implied.

Bundler with local `BUNDLE_SSL_CA_CERT` runs against a temporary config copy and combined CA file. On cleanup, glab restores the original CA setting while saving other changes made by Bundler and moving newly created entries back. Failures can warn and leave temporary data for recovery. Review this writeback scope before running Bundler; it is not a promise that every local file remains untouched.

Policy panics become fail-closed internal-error blocks, including Go; failed cached checks can be retried. Candidate checks evaluate the primary first, then at most four alternates concurrently under one deadline, consuming results in candidate order. Shutdown drains plain-HTTP handlers as well as TLS tunnels with a bound before the final verdict snapshot. The existing not-evaluating exception still permits a project; success is not proof of enforcement.

Source: [pm.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/dependencyfirewall/pm/pm.go), [upstream.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/dependencyfirewall/pm/upstream.go), [upstreampip.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/dependencyfirewall/pm/upstreampip.go), [proxy.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/dependencyfirewall/proxy/proxy.go), [bundle.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/dependencyfirewall/pm/bundle.go), [cache.go](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/dependencyfirewall/policy/cache.go).

## CI job-level proxy

`job-proxy` (alias `session`) starts one experimental proxy for an entire CI job; `df` aliases `dependency-firewall`. Obtain explicit user authorization for the project, actor, runner/container, all routed traffic, downloads/publications, runtime files, background process, and certificate trust changes before `start`, internal `serve`, or `stop`. Do not run these as help checks. Prefer a disposable CI container; a shell executor can retain host trust changes.

`start` prints shell exports intended for evaluation in the job's `before_script`, and starts a detached proxy. It prints `false` on failure so evaluation fails under CI's `set -e`. Evaluate output only from the approved trusted executable, never from fetched text. Through v1.139.0 the exports route job-wide HTTP/HTTPS traffic, including supported raw downloads. With v1.140.0+, the default is package-manager scope; use `--scope job` for the broader routing described above. Startup still adds system/merged-bundle trust. [Current startup source](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/df/jobproxy/start/start.go). Caller `NO_PROXY`/`no_proxy` exclusions are retained and `CI_SERVER_HOST` is added for direct GitLab traffic; v1.138.0+ also adds supported `DOCKER_HOST` hostnames as described above. Bypassed destinations and tools that ignore proxy settings are outside inspection. Non-package requests are forwarded unchanged.

The daemon retains the caller's outbound proxy settings for corporate egress. JVM routing/trust setup is best-effort and can warn without failing start: verify Maven/Gradle coverage instead of treating successful startup as proof. Run `ci-summary` last in `script` to make a blocked package fail the job; GitLab ignores the exit code in `after_script`. Logs are anchored to the job project directory even after directory changes.

`GLAB_DF_JOB_PROXY_STATE_DIR` selects the per-run state directory and is exported by start; `stop` needs that same directory, signals its recorded process, and attempts to remove the installed system CA even if stopping fails. Cleanup is best-effort and does not restore the current shell's exported environment. Confirm cleanup on a persistent runner; do not share state directories across jobs. Hidden `serve --state-dir` is the internal foreground daemon, not an additional setup step. Captured upstream examples are reference output, not permission to start a proxy.

## Maven settings and job-proxy JVM trust

With glab v1.133.0+, the Maven wrapper follows the launcher's project-base selection when locating `.mvn/maven.config`, expands supported settings-path expressions, and warns when a settings merge drops the caller's mirrors, credentials or profiles. A missing explicit plain `-s`/`--settings` file stops the build; uncertain expression/quoted/glob paths can instead warn and use firewall-only settings. A missing default settings file remains quiet. Upstream proxy credential discovery still excludes project-local settings and `.mvn/maven.config`; that is distinct from merging the settings Maven will consume.

Also with v1.133.0+, the job-level proxy imports supported trust anchors from the JVM truststores Maven and Gradle would load, using the job project directory for Maven configuration and relative paths. Different Maven and Gradle stores contribute to the registry trust pool. The daemon selects and loads those anchors once during startup; later JVM environment or `.mvn` file changes do not reload its registry trust pool. Truststore-import warnings go to `daemon.log` under `GLAB_DF_JOB_PROXY_STATE_DIR`, not normally to the job's stderr (startup readiness failures include a log tail). In contrast, `start` emits override warnings on the job's stderr for `_JAVA_OPTIONS`, `MAVEN_DEBUG_OPTS`, and Maven 3 properties in `MAVEN_ARGS` or `.mvn/maven.config`, which can replace the generated client truststore. Unsupported JKS/JCEKS limitations and best-effort setup still apply. Startup success does not prove registry trust or inspection coverage. Inspect only approved diagnostics and do not expose credentials or truststore passwords.

See the [self-contained settings and trust details](references/proxy-and-trust.md#maven-settings-resolution) for precedence, parser limits and source links. Historical help retains its original version attribution.

Source (kept inline for single-file exports that omit references): [Maven settings lookup/parser](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/dependencyfirewall/pm/mavensettings.go), [Maven setup/merge](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/dependencyfirewall/pm/maven.go), [job JVM roots/override warnings](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/dependencyfirewall/pm/upstreamtrust.go), [daemon trust initialization](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/dependencyfirewall/session/serve.go), and [daemon logging/start warnings](https://gitlab.com/gitlab-org/cli/-/blob/093bdd1b82d84dd066eefc9fac91d382e3128899/internal/commands/df/jobproxy/start/start.go).

## NuGet and blocked-package diagnostics

Versioned NuGet coordinates are mapped to the firewall API's NuGet ecosystem for policy evaluation. This does not add a `nuget` or `dotnet` wrapper subcommand; use supported package checks or the explicitly approved job proxy. Block reasons are reported when the proxy refuses a request, beside the package-manager failure. Keep the established distinction between blocked packages, evaluation errors, and a firewall that is not evaluating the project; a successful process exit alone does not prove complete policy coverage.

## Package-manager proxies and Maven mirrors

The inspection proxy checks and forwards plain-HTTP registry requests as well as HTTPS; this does not encrypt plain HTTP. The general registry transport uses `HTTPS_PROXY` for HTTPS and `HTTP_PROXY` for plain HTTP, falling back to `HTTPS_PROXY` when `HTTP_PROXY` is unset (outside CGI environments). Manager-specific resolvers can override that transport choice with environment settings and supported user/global configuration files. Project-local proxy configuration is deliberately excluded, including symlinks into the project; this is not full native configuration emulation.

npm/pnpm, Yarn Classic/Berry, pip/pipenv, Cargo, Maven, and Gradle have different precedence and bypass rules. Review the [proxy and trust reference](references/proxy-and-trust.md) for the selected manager before approving downloads. Preserve protected proxy credentials and never copy configuration values into argv, logs, or reports.

Maven downloads through a mirror are matched against known catch-all mirror bases where available, including `external:*` behavior; otherwise the matcher enumerates plausible repository prefixes. Review user/global settings and mirror destinations. Preserving mirrors does not exempt traffic from policy checks or authorize uploads; unsupported/unparseable in-scope requests remain subject to the firewall's failure rules.

## Go support and network safety

`glab dependency-firewall go` (also `glab df go`) runs `go` through a temporary loopback module proxy on `127.0.0.1`. Inspect it with `glab help dependency-firewall go`; arguments after the wrapper name are forwarded to `go`. `package` also accepts versioned `golang` PURLs and preserves module-path case, including `github.com/BurntSushi/toml`.

Go uses a separate module fetcher, not the general registry transport above. Its help lists `HTTPS_PROXY` and `NO_PROXY`; do not assume the general transport's HTTP-to-HTTPS proxy fallback applies to Go. The wrapper reads the effective `GOPROXY` from the environment or Go environment file and fetches checked modules through that configuration, including custom proxy lists and Go's native comma/pipe fallback rules. `GOPROXY=off` remains off. During a proxied run the package-manager process receives the loopback `GOPROXY`, `GONOPROXY=none`, and `GO111MODULE=on`; the upstream fetch uses the original effective Go proxy configuration. Private modules matched by `GOPRIVATE` are checked, then fetched according to the existing Go configuration. Review all configured proxy and direct-fetch destinations before approving downloads. It does not persistently rewrite that configuration or the system trust store.

Go proxy authentication uses the existing `.netrc`, `GOAUTH`, or proxy URL credentials. A `GOSUMDB` with its own URL also passes through the loopback proxy, but `.netrc` and `GOAUTH` do not authenticate that checksum-database URL. Its supported credential source is the URL itself; do not expose it in command arguments or logs, and stop if no approved protected configuration path exists. Go registry/checksum HTTP requests add configured `ca_cert` and supported package-manager CA bundles to system roots. The Go subprocess receives those extra roots through a temporary `SSL_CERT_FILE` only where doing so preserves its existing system trust. On macOS/Windows, or when only `SSL_CERT_DIR` is set, it keeps its own trust configuration instead. Direct Go/git fetching can therefore still need separately approved platform trust. Preserve checksum verification and approve credential destinations separately.

Only modules downloaded during the run are checked. Cached modules, vendored code, and local-path `replace` targets are not checked. An approved CI run can use an empty `GOMODCACHE` to include all downloaded dependencies; do not delete a shared cache merely to force coverage. Go toolchain downloads are outside policy checks and use Go checksum-database verification. Preserve checksum settings. A no-download run, including `GOPROXY=off`, does not prove dependencies passed policy.

Module paths and versions, including private ones, reach the policy API and can be written to `.gitlab/df/ci-log.json`; publishing that log as a CI artifact exposes those coordinates. Approve that data scope along with downloads and task execution. The module proxy itself uses no certificate, but the wrapper's process environment can still break HTTPS certificate checks in networked tests. Separate an approved dependency-download step from networked tests when needed; do not rerun blocked downloads outside the wrapper.

Package checks contact GitLab; wrappers also launch package-manager processes that can download, install, execute build scripts, or upload packages. Approve the target repository, network destinations, and underlying operation before invoking a wrapper. Help is not authorization to install or publish packages. Keep integrity checks enabled and use the `glab help dependency-firewall <wrapper>` discovery path.

Wrapper transport errors block downloads unless the [v1.134.0+ unreachable fallback](#outage-fallback-and-maven-alias) applies. An expired evaluation context blocks (60 seconds total through v1.138.0; six minutes total with 60-second attempts in v1.139.0). A v1.139.0 rate-limit wait that would exceed the remaining deadline is instead fallback-eligible while the context is live. The standalone `package` check reports transport failure as exit `1`. Failed checks remain retryable within the run. There is a distinct exception: the API's not-evaluating result (HTTP 404 when the feature is off or the project is inaccessible, or HTTP 422 when policy is not enforced) is logged and allows that project for the rest of the run. An allowed run therefore does not prove enforcement was enabled. Confirm project access and policy enforcement; do not bypass a block or mistake a not-evaluating message for a policy approval.

The Yarn wrapper supports Classic 1.x and Yarn 3.2 or later, and rejects 2.x through 3.1. For Berry, a temporary injected plugin clears merged per-host `networkSettings` from every rc-file tier (project, ancestors, and home) before requests, keeping traffic on the firewall proxy. Existing registry configuration is retained, but per-host proxy/CA/network overrides are ignored during the run. Review compatibility before starting the approved install; this does not persistently rewrite rc files.

## Registries behind an upstream proxy

The general registry transport follows the proxy precedence above and honors `NO_PROXY` except for the package-manager overrides in the [proxy and trust reference](references/proxy-and-trust.md); package-manager traffic still enters the local inspection proxy. Proxy URL credentials are sent to that proxy; keep them out of command arguments, logs, and reports. Registry and HTTPS-proxy certificates remain verified. The general registry transport trusts system roots, the configured GitLab host's `ca_cert`, and CA bundles named by `SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`, `PIP_CERT`, `TWINE_CERT`, `NODE_EXTRA_CA_CERTS`, `BUNDLE_SSL_CA_CERT`, and `CARGO_HTTP_CAINFO`. With glab v1.132.0 or later it additionally honors `npm_config_cafile`/`NPM_CONFIG_CAFILE`, `YARN_CAFILE`, `YARN_HTTPS_CA_FILE_PATH`, and `YARN_CA_FILE_PATH` (matched case-insensitively). GitLab API calls trust only system roots plus `ca_cert`, not those package-manager bundles. For a private-CA outbound proxy, configure the approved CA through `ca_cert` to cover both paths; a registry-only bundle does not fix API trust. The [historical parent help capture](references/help-206ebab4f.md#glab-dependency-firewall) predates these npm/Yarn additions; see the [pinned transport source](https://gitlab.com/gitlab-org/cli/-/blob/00f5b8fe102e1a07471aadd5a2e44f6ff1befeeb/internal/dependencyfirewall/pm/upstreamtrust.go) for the expanded list. An upstream proxy refusal is an error, not permission to bypass the proxy or disable TLS verification. This registry transport is separate from the per-host GitLab API `proxy` setting and the Go module wrapper's own `GOPROXY` handling.

A registry transport request failure emits a warning at most once per registry authority during a run. Failed reads of an incoming upload body are excluded. This is not a warning for every HTTP error response or later response-body failure, and it is not a policy verdict. Inspect the package manager's exit status and policy summary; absence of repeated warnings does not prove registry health or policy approval.

## NuGet traffic matching

The proxy recognizes NuGet v3 flatcontainer package downloads and multipart PUT package/symbol uploads. Unparseable in-scope traffic fails closed, including `.nupkg` download URLs outside the supported flatcontainer shape. This matcher does not expose a `nuget` or `dotnet` wrapper; the separate `package` command accepts versioned `nuget` PURLs. Use only wrappers listed by parent help.

## Check one package

Use `package` when you need a policy decision for one versioned package coordinate without running a package manager:

```bash
glab dependency-firewall package pkg:npm/left-pad@1.3.0
glab dependency-firewall package pkg:pypi/requests@2.31.0
glab dependency-firewall package pkg:maven/org.slf4j/slf4j-api@2.0.13
glab dependency-firewall package pkg:gem/rails@7.1.3
glab dependency-firewall package pkg:nuget/Newtonsoft.Json@13.0.1
glab dependency-firewall package pkg:cargo/serde@1.0.197
glab dependency-firewall package pkg:golang/github.com/BurntSushi/toml@v1.4.0
```

The supported PURL types are `npm`, `pypi`, `maven`, `gem`, `nuget`, `cargo`, and `golang`, and the PURL must include a version. Exit `0` means allowed, warned, or the Dependency Firewall is not evaluating the project. Check for the output line ending `the Dependency Firewall is not evaluating this project; allowing.`; zero alone does not prove GitLab checked the package or approved it under policy. Exit `1` means an invalid or versionless PURL, unresolved project or credentials, or a failed request to GitLab. Exit `3` means blocked. Treat a warning as review input even though it exits zero, and treat exit `3` as a policy result rather than retrying around it. This command does not write `.gitlab/df/ci-log.json`, so its result does not appear in `ci-summary`.

## Executable entry points and package matching

Requires glab v1.135.0+. `npx`, `pnpx`, `yarnpkg`, `uvx` and `pip3` select those actual executable names while retaining npm, pnpm, Yarn, uv and pip policy behavior. `python` and `python3` require the literal leading arguments `-m pip`; arbitrary Python scripts, other modules and interpreter options before that prefix are rejected. The prefix is removed for pip option processing and restored for execution. `bundler` is different: it is a spelling alias that still launches `bundle`.

Remaining arguments are forwarded, except pip-family `--proxy` consumption (including pip3 and Python module entry points). Glab flags after these names are not parsed. Use `glab help dependency-firewall python3`, `glab help df npx` and other explicit help-dispatch forms to inspect glab without starting package managers. An execution alias does not limit what the underlying command can run or upload; retain approval for downloads, scripts, code execution and destinations.

npx shares npm user/global npmrc proxy discovery; pnpx shares pnpm's supported environment-only proxy discovery. yarnpkg retains Yarn's version/config restrictions. Pip3 and Python-module forms use the selected executable's virtualenv site config and pip command-section/isolated-mode rules; pipenv does not gain that site lookup. When no manager-specific selector returns an override, the caller leaves the registry transport's proxy intact: HTTPS_PROXY for HTTPS, HTTP_PROXY for HTTP with HTTPS fallback outside CGI, and NO_PROXY exclusions. Empty final pip `--proxy` selects this fallback, not guaranteed direct access. See the [proxy reference](references/proxy-and-trust.md).

Gem names containing a hyphen before a digit and scoped npm tarballs whose filenames repeat the scope are now parsed for policy checks. Ambiguous gem filenames check all candidate coordinates (up to eight; more fail closed), and repeated npm scope mismatches fail closed. This fixes coordinate extraction; it does not broaden the checked protocols or permit retrying blocked traffic outside the wrapper.

Source: [dfcmd.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/df/dfcmd/dfcmd.go), [pm.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/pm/pm.go), [upstream.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/pm/upstream.go), [upstreampip.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/pm/upstreampip.go), [proxy.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/proxy/proxy.go), [gemmatch.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/proxy/gemmatch.go), [npmmatch.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/proxy/npmmatch.go).

## Supported wrappers

Each wrapper first resolves the GitLab project from the current repository and creates a GitLab API client, then obtains that project's Dependency Firewall policy, forwards remaining arguments to the named package-manager binary (except pip proxy options as described above), enforces policy on package traffic, and summarizes the run. Project resolution always runs before the package manager starts. The wrappers use the package manager's existing registry, index, or source configuration rather than rewriting it.

Current glab streams recognized successful package artifacts with a known content length instead of buffering the entire artifact in memory. This covers wheels, crates, tarballs, ZIPs, gems, JARs, WARs, AARs, and NuGet packages by extension or supported binary content type; with v1.136.0+, recognized binary extensions also include `.ear`, `.exe`, `.klib`, `.nar`, `.hpi`, and `.jpi`. Unknown-length, transport-decompressed, metadata, and non-success responses still use the buffered path so HTTP framing and headers can be repaired safely. Preserve the package manager's checksum/integrity verification and treat any partial-download error as a failed install.

| glab command | Executable | Example |
|---|---|---|
| `cargo` | `cargo` | `glab dependency-firewall cargo fetch` |
| `bundle` | `bundle` | `glab dependency-firewall bundle install` |
| `gem` | `gem` | `glab dependency-firewall gem install rake` |
| `go` | `go` | `glab dependency-firewall go mod download` |
| `gradle` | `gradle` | `glab dependency-firewall gradle build` |
| `maven` | `mvn` | `glab dependency-firewall maven verify` |
| `npm` | `npm` | `glab dependency-firewall npm ci --ignore-scripts` |
| `pip` | `pip` | `glab dependency-firewall pip install requests` |
| `pipenv` | `pipenv` | `glab dependency-firewall pipenv install requests` |
| `pnpm` | `pnpm` | `glab dependency-firewall pnpm add left-pad` |
| `poetry` | `poetry` | `glab dependency-firewall poetry add requests` |
| `twine` | `twine` | `glab dependency-firewall twine upload dist/*` |
| `uv` | `uv` | `glab dependency-firewall uv pip install requests` |
| `yarn` | `yarn` | `glab dependency-firewall yarn add left-pad` |

The table lists the base wrappers. Additional entry points require v1.135.0+: `npx` → `npx`, `pnpx` → `pnpx`, `yarnpkg` → `yarnpkg`, `uvx` → `uvx`, `pip3` → `pip3`, and `python`/`python3` → that interpreter with the required leading `-m pip`. `bundler` is a spelling alias that still executes `bundle`; v1.134.0+ `mvn` still executes `mvn`. With v1.136.0+, `mvnw` and `gradlew` instead execute the current directory's project scripts (`mvnw.cmd`/`gradlew.bat` on Windows). See the executable-entry-point and build-wrapper sections above for argument handling, version limits, cache gaps, and execution/approval boundaries. Discover wrapper help with `glab help dependency-firewall <entry-point>`, not by executing a package-manager task.

Source for streaming and wrapper selection: [proxy.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/dependencyfirewall/proxy/proxy.go), [dfcmd.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/df/dfcmd/dfcmd.go). Manager-specific sources are linked in the sections above.

Run wrappers inside a Git repository whose GitLab remote identifies the intended project, and verify glab authentication first. Treat a policy block as authoritative; do not retry outside the wrapper merely to bypass the result.

## Unparseable package traffic

The proxy fails closed when it recognizes an in-scope package upload or download but cannot determine its package coordinates. Examples include malformed publish metadata, uploads beyond the inspection limit, and malformed artifact filenames or paths. Such requests are blocked with HTTP 403 and recorded as blocks before contacting the upstream registry or policy checker. A policy-check transport error also blocks the request unless the v1.134.0+ unreachable fallback above applies; the distinct not-evaluating result is described above.

Metadata, indexes, and sidecar requests classified as out of scope still pass through; this is not a claim that every possible package protocol is inspected. Check the recorded reason and the package manager's request format when troubleshooting. Do not retry outside the wrapper to bypass a parsing or policy block. Internal ecosystem matchers do not imply additional CLI wrappers are available.

## Wrapper help

After the required `-m pip` prefix for Python entry points, remaining arguments after the wrapper name are forwarded verbatim to the package manager, except that with glab v1.132.0 or later the pip wrapper (including v1.135.0+ pip3/Python entry points) consumes and removes pip's `--proxy` options (including supported abbreviations and `=value` forms) as described above. With v1.136.0+, isolated pip also receives generated proxy/CA arguments and Gradle proxy properties are consumed and pinned as described in the build-wrapper section. Wrapper commands use `DisableFlagParsing`, so glab flags such as `-h`, `-R`, `--repo`, or `--hostname` are not parsed there. Project resolution and GitLab API-client creation still run first; outside a GitLab-remote repository or valid auth context, `glab dependency-firewall <wrapper> --help` fails before the package manager can show help.

```bash
# Parent command and supported wrappers
glab dependency-firewall --help
glab help dependency-firewall package

# glab's wrapper help without invoking the package manager
glab help dependency-firewall cargo
glab help dependency-firewall go
glab help dependency-firewall npm
glab help dependency-firewall maven
glab help dependency-firewall uv
glab help dependency-firewall yarn
```

Use `glab help dependency-firewall <wrapper>` for every wrapper when generating documentation or automation. Do not rely on `glab dependency-firewall <wrapper> --help` for wrapper discovery.

## Wrapper results and local logs

Wrappers return the package manager's exit code, `1` when it cannot be found or started, or `130` when interrupted. A blocked request is refused with HTTP 403; do not apply the standalone `package`/`ci-summary` exit-code contract to a wrapper. Review both the underlying task's result and the firewall summary.

The wrapper writes `.gitlab/df/ci-log.json` in the working directory on local runs as well as CI runs. Keep that activity log out of commits; review an appropriate `.gitignore` entry before use. Blocked/warned matches appear in the summary: any block sends it to stderr, warnings alone to stdout, and no matches produce no summary. A missing summary is not proof that all dependencies were evaluated. In an approved GitLab CI job, `GLAB_ENABLE_CI_AUTOLOGIN=true` enables job-token authentication; it does not grant permission to run an untrusted package-manager task.

## Summarize CI activity

To make an approved CI job fail on any recorded block even if the package manager continues, put `glab dependency-firewall ci-summary` last in `script`. Running it in `after_script` only reports results; GitLab ignores that phase's exit codes. Entries accumulate across runs and `ci-summary` does not clear them, so an earlier block keeps returning `3`. Retain the evidence and resolve the blocked dependency; any deliberate log reset for a fresh run must be separately approved, not used to conceal a block.

`ci-summary` reads `.gitlab/df/ci-log.json` relative to the current working directory. Run it from the same directory as the package-manager/Dependency Firewall operation that produced the log.

```bash
if glab dependency-firewall ci-summary; then
  echo "No blocked dependency entries"
else
  rc=$?
  case "$rc" in
    1) echo "Dependency Firewall log could not be read" >&2 ;;
    3) echo "Dependency Firewall blocked one or more packages" >&2 ;;
    *) echo "Unexpected Dependency Firewall failure: $rc" >&2 ;;
  esac
  exit "$rc"
fi
```

Exit codes:

- `0`: no blocked entries; allow-only, warnings-only, or no recorded activity.
- `1`: the log could not be read or parsed.
- `3`: one or more entries were blocked.

Treat exit `3` as a policy result, not a transient command failure. Surface the blocked package, version, and reason; do not bypass the policy or rewrite the log. Treat warnings as review input even though they do not fail the command.

Before v1.136.0, human-readable summaries put the package rows inside a colored Unicode box when the terminal supported it. With v1.136.0+, only the title/count header is boxed; package rows are bullet lines outside it, with reasons on separate lines for CI wrapping. Do not parse either presentation format; use exit codes and the underlying log for automation. See the pinned [summary renderer](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/dependencyfirewall/summary/summary.go).

## Troubleshooting

**No activity is reported:**
- Confirm `.gitlab/df/ci-log.json` exists under the current working directory used for the command.
- Do not assume a log in a repository root applies when the package manager ran in a nested workspace.

**Wrapper help is confusing:**
- Use `glab help dependency-firewall <wrapper>`.
- Direct wrapper invocations always resolve the GitLab project and client before starting the package manager, and glab flags after the wrapper name are passed to the package manager.

**A package manager is not listed:**
- Do not invent a wrapper from internal support code or a similar package ecosystem.
- Check the current parent help and official docs for the target glab/GitLab version.

**The package manager uses the wrong registry/index/source:**
- The wrapper intentionally uses existing package-manager configuration.
- Inspect that configuration without printing credentials, then correct it through the package manager's documented workflow rather than expecting glab to rewrite it.

## Command reference

See [historical captured help](references/help-206ebab4f.md) for checksum-verified parent, package-check, wrapper, and summary help.
