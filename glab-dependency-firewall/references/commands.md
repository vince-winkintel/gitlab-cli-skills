# glab dependency-firewall command reference

Retained binary help fences are historical, unchanged, and retain their original provenance. New v1.140.0 behavior below is source-backed authored guidance, not a new capture.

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


The retained help fences below are historical and unchanged; v1.139.0 behavior is described in authored source-backed sections.

## Job routing and policy checks (glab v1.139.0+)

Maven now has a separate job-proxy listener when its own upstream selection differs from the default; generated global `-gs` settings name that listener. Selection reads user settings and the global settings of `mvn` on PATH, with protocol and `nonProxyHosts` fallbacks. An active user HTTPS proxy can bypass the firewall for HTTPS repositories; a user HTTP proxy bypasses plain HTTP, while HTTPS can still reach the firewall and use Maven's selected HTTPS proxy or HTTP fallback. If user proxies cover all HTTPS hosts, the dedicated listener is omitted. Missing/empty `<active>` defaults true; other values are active only for case-insensitive `true`. Warnings are advisory, not proof of coverage or path safety.

No manager-specific options means the caller retains its default outbound transport: environment `HTTPS_PROXY`/`HTTP_PROXY` and `NO_PROXY` can still apply. It does not mean direct-only networking. Trace generated routing, user overrides and the caller transport together. Maven/Gradle still preserve JVM trust through generated truststores; later user settings or JVM options can bypass/replace these. Job setup's Java routing remains best effort.

CONNECT classifies traffic before interception: HTTP/1.x is checked, TLS offering HTTP/1.1 (or no usable ALPN) is intercepted, while h2-only TLS, h2c/gRPC and other non-HTTP protocols relay unchanged through the selected upstream transport. Server-first protocols get a bounded initial wait. WebSocket upgrade is relayed after its opening request; other upgrades are suppressed to keep subsequent HTTP/1.1 checked. Ordinary non-package HTTP is forwarded; this is not an egress filter and does not cover every protocol. Root `/downloads/<name>.gem` and `/gems/<name>.gem` are recognized; a mirror prefix is accepted for `gems`, but not for `downloads`. The immediate parent must be the download directory; a nested file does not match.

A shared evaluation gate pauses checks after 429, uses Retry-After/reset guidance or jittered exponential backoff, and probes with one call before releasing the rest. Each attempt has up to 60 seconds within a six-minute check deadline (60 seconds plus five minutes for rate-limit waits). If the scheduled retry (including jitter) would fall after that deadline, the gate returns an unreachable error immediately. Only wrappers and the job proxy can use a valid project fallback; standalone `package` reports transport failure. Actual expiry of the check context blocks. The policy-summary fetch and daemon readiness use the shorter attempt timeout. Dropped connections (unexpected EOF/reset/broken pipe) can retry evaluation; an already processed request can duplicate audit/activity events even though the verdict is the same. Invalid certificates are not classified as unreachable. Existing explicit fallback policy and tracked-file rejection still apply; never turn this into an unconditional allow. These changes reach wrappers, job daemon and explicit package checks, not just the release-note command.

Source: [maven.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/pm/maven.go), [upstream.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/pm/upstream.go), [groups.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/session/groups.go), [jvmtrust.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/session/jvmtrust.go), [proxy.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/proxy/proxy.go), [tunnel.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/proxy/tunnel.go), [gemmatch.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/proxy/gemmatch.go), [rest.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/rest.go), [ratelimit.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/ratelimit.go), [summary.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/summary.go), [package.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/df/package/package.go).


Retained help captures below and in linked references are historical; their bytes and original provenance are unchanged. New behavior is described in source-backed prose.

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


Historical complete help: [v1.135.0 captures](help-97b6c4d83.md). Older help fences below are historical; their bytes and normalization are retained.

## Executable entry points and package matching

Requires glab v1.135.0+. `npx`, `pnpx`, `yarnpkg`, `uvx` and `pip3` select those actual executable names while retaining npm, pnpm, Yarn, uv and pip policy behavior. `python` and `python3` require the literal leading arguments `-m pip`; arbitrary Python scripts, other modules and interpreter options before that prefix are rejected. The prefix is removed for pip option processing and restored for execution. `bundler` is different: it is a spelling alias that still launches `bundle`.

Remaining arguments are forwarded, except pip-family `--proxy` consumption (including pip3 and Python module entry points). Glab flags after these names are not parsed. Use `glab help dependency-firewall python3`, `glab help df npx` and other explicit help-dispatch forms to inspect glab without starting package managers. An execution alias does not limit what the underlying command can run or upload; retain approval for downloads, scripts, code execution and destinations.

npx shares npm user/global npmrc proxy discovery; pnpx shares pnpm's supported environment-only proxy discovery. yarnpkg retains Yarn's version/config restrictions. Pip3 and Python-module forms use the selected executable's virtualenv site config and pip command-section/isolated-mode rules; pipenv does not gain that site lookup. When no manager-specific selector returns an override, the caller leaves the registry transport's proxy intact: HTTPS_PROXY for HTTPS, HTTP_PROXY for HTTP with HTTPS fallback outside CGI, and NO_PROXY exclusions. Empty final pip `--proxy` selects this fallback, not guaranteed direct access. See the [proxy reference](proxy-and-trust.md).

Gem names containing a hyphen before a digit and scoped npm tarballs whose filenames repeat the scope are now parsed for policy checks. Ambiguous gem filenames check all candidate coordinates (up to eight; more fail closed), and repeated npm scope mismatches fail closed. This fixes coordinate extraction; it does not broaden the checked protocols or permit retrying blocked traffic outside the wrapper.

Source: [dfcmd.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/df/dfcmd/dfcmd.go), [pm.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/pm/pm.go), [upstream.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/pm/upstream.go), [upstreampip.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/pm/upstreampip.go), [proxy.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/proxy/proxy.go), [gemmatch.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/proxy/gemmatch.go), [npmmatch.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/dependencyfirewall/proxy/npmmatch.go).


## Outage fallback and Maven alias

Requires glab v1.134.0 or later. This is a source-backed summary, not a new binary help capture. Historical help below or in references retains its original version and normalization.

Wrappers and the job proxy can apply the project's unexpired `allow` or `warn` unreachable fallback when GitLab cannot be reached. They fetch and store `.gitlab/df/policy-summary.json`; a stored summary is usable only for the matching host/project and only when Git confirms the file is untracked. The job needs `git` and a repository checkout; `GIT_STRATEGY: none` has no stored fallback. A separately approved CI cache can preserve this file through `cache:paths`. Never commit it, forge its contents, extend its expiry, or change policy to bypass a block.

Expiry is checked on every evaluation. Missing, expired, mismatched, unknown or block-valued summaries keep errors blocked. The implementation recognizes selected unreachable conditions, including HTTP 429 and most 5xx except 501, and some dial/temporary network errors. Authentication/TLS failures, DNS not-found, and canceled/expired contexts are not a general allow path. The separate 404/422 not-evaluating behavior still allows the project for the run; neither that nor an outage fallback proves a dependency passed policy. Standalone `package` does not load this fallback.

- v1.134.0–v1.138.0: the [60-second total evaluation deadline](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/dependencyfirewall/policy/policy.go) blocks on expiry.
- v1.139.0: each attempt has up to 60 seconds within a [six-minute total deadline](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/policy.go). A 429 wait (including jitter) that would exceed the remaining check time is [rejected immediately](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/ratelimit.go) as unreachable, so a valid `allow` or `warn` fallback can apply. The gate checks the remaining deadline, not a separate five-minute cutoff. If the [evaluation context has already expired](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/policy/summary.go), including during a request, the check blocks instead.

`mvn` is an alias for `maven`, including `glab df mvn`. Use `glab help dependency-firewall mvn` or `glab help df mvn` to inspect it without launching Maven. Unknown firewall subcommands now fail instead of printing help with a successful exit; invoking the parent without a subcommand still prints help. Maven settings parsing joins multiline XML declarations before checking their encoding; this does not add arbitrary-encoding support or remove the settings fallback limitations.

Proxy clarification: verified against glab v1.134.0 source; this clarification does not raise the commands' earlier compatibility minima. This proxy is not an egress filter: out-of-scope traffic is forwarded and supported inspection does not constrain all reachable hosts. A missing manager-specific proxy selection leaves the caller's default registry transport in effect: HTTPS uses `HTTPS_PROXY`, HTTP uses `HTTP_PROXY` with HTTPS fallback when absent outside CGI, and `NO_PROXY` applies. An explicit manager direct-selection is different from no selection. Through v1.138.0 the job daemon uses the default registry transport for Maven. In v1.139.0 it can create a Maven-specific listener; user proxy bypass and default-transport fallbacks still apply as described above. [v1.139.0 source](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/dependencyfirewall/session/groups.go). GitLab API proxy/trust settings and Go's module fetcher remain separate. Review the actual configured destinations without printing proxy credentials.

Source: [summary.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/policy/summary.go), [cache.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/policy/cache.go), [pm.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/pm/pm.go), [serve.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/session/serve.go), [upstream.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/pm/upstream.go), [proxy.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/proxy/proxy.go), [mavensettings.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/dependencyfirewall/pm/mavensettings.go), [df.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/df/df.go), [maven.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/df/maven/maven.go).


> **Help provenance — capture key `9b430a11f`:** official macOS arm64 glab v1.130.0; source commit `9b430a11f95ec78d87f19be071d1c381d8803630`; binary archive SHA-256 `5791b652e774e4eca85afba1ebfd9db8498138c3311e0ed0a39d19590311f232`. Adjacent `9b430a11f` markers preserve complete binary stdout except trailing spaces/tabs, including Fang headings and original product spelling. Existing legacy product-spelling normalization remains separately scoped; it is not byte-exact.

> **Help capture `519ea19f7`.** Official glab v1.128.0 macOS arm64 binary; source commit `519ea19f7d3e9c701a4063f277ae27254bbafdad`; binary archive SHA-256 `541cdde6a0f706b4b69fed9fb558b421a361f63408d072d78ffdf304aee04248`. Only fences with this adjacent key use this provenance. Each complete stdout capture preserves leading spaces, blank lines, Fang uppercase headings, spelling (including `Gitlab`), examples, wrapping, and truncation; only trailing spaces/tabs are removed. Other captures retain their prior provenance and bytes. Current markers override historical unmarked labels.

## dependency-firewall

Alias: `df`

<!-- help-capture: 9b430a11f:c3ed49a2b30b -->

````text

  Commands to configure GitLab Dependency Firewall for local package
  managers, run local package managers with a summary of blocked or
  flagged packages, and view activity during the current session.

  Each package manager command, like `glab dependency-firewall npm`, runs the package manager binary and forwards every
  argument to it verbatim. While the package manager runs, the command:

  1. Starts a local proxy and routes the package manager's HTTPS traffic through it.
  1. Reads the name and version of each package the package manager downloads or publishes.
  1. Asks GitLab to evaluate the package against the policies for the project in your Git remote.
  1. Refuses blocked packages with a `403 Forbidden` response, and lets allowed and warned packages through.
  1. Records blocked and warned packages in `.gitlab/df/ci-log.json` and prints a summary.

  When the package manager finishes, the command prints a summary of the packages that matched your policies. A `✖`
  marks a blocked package, and a `▲` marks a package with a warning. If no package matched, the command prints no
  summary. A run with at least one blocked package prints the summary to standard error. A run with only warnings prints
  it to standard output.

  Evaluation results are cached for the length of a run, so a package that appears many times in a dependency tree is
  evaluated once.

  If GitLab can't evaluate a package, the command blocks it. If the Dependency Firewall isn't evaluating the project,
  the command allows every package.

  The command does not change your registry configuration. For the length of the run, it sets environment variables that
  route the package manager's traffic through the proxy and make the package manager trust the proxy certificate. Your
  existing CA bundles stay trusted.

  To reach package registries, the proxy uses the outbound proxy in `HTTPS_PROXY`, including any credentials in its URL.
  For plain-HTTP registries it uses `HTTP_PROXY` instead, when that's set. For npm and pnpm, `HTTPS_PROXY` takes
  precedence over `HTTP_PROXY` for plain-HTTP registries too, matching those tools. It connects directly to the hosts
  listed in `NO_PROXY`. Some package managers have proxy environment variables of their own, such as
  `npm_config_https_proxy`, `YARN_HTTPS_PROXY`, `PIP_PROXY`, and `CARGO_HTTP_PROXY`. The proxy reads those variables
  first, so for those package managers the outbound proxy can differ from `HTTPS_PROXY` and `HTTP_PROXY`. The `proxy`
  setting in your glab configuration applies only to GitLab API calls.

  Connections to package registries trust the system certificates, the certificate in the `ca_cert` setting for your
  GitLab host, and the CA bundles in `SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`, `PIP_CERT`, `TWINE_CERT`,
  `NODE_EXTRA_CA_CERTS`, `BUNDLE_SSL_CA_CERT`, and `CARGO_HTTP_CAINFO`. GitLab API calls trust only the system
  certificates and `ca_cert`, so if your outbound proxy uses a private certificate authority, set `ca_cert` to that CA
  to cover both. Module downloads by `glab dependency-firewall go` trust only the system certificates or
  `SSL_CERT_FILE`.

  The command writes `.gitlab/df/ci-log.json` to the working directory on every run, including local runs. Add
  `.gitlab/df/` to your `.gitignore` file.

  To run a package manager command in a GitLab CI/CD job, set `GLAB_ENABLE_CI_AUTOLOGIN` to `true` so the command signs
  in with the CI/CD job token. When the firewall blocks a package, the install fails, and so does the job. For more
  information, see CI/CD auto-login.

  ```yaml
  install:
    variables:
      GLAB_ENABLE_CI_AUTOLOGIN: "true"
    script:
      - glab dependency-firewall npm ci
  ```

  Package manager commands exit with the following codes:

  | Exit code | Meaning |
  |-----------|---------|
  | The package manager exit code | The package manager ran and exited. |
  | `1` | The package manager was not found on your `PATH` or could not start. |
  | `130` | The run was interrupted or stopped, for example, with Control+C or when a CI/CD job is canceled. |

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall <command> [command] [--flags]

  COMMANDS

    bundle <bundle args>  Run Bundler through the GitLab Dependency Firewall. (BETA)
    cargo <cargo args>    Run Cargo through the GitLab Dependency Firewall. (BETA)
    ci-summary            Summarize Dependency Firewall activity from the CI log. (BETA)
    gem <gem args>        Run gem through the GitLab Dependency Firewall. (BETA)
    go <go args>          Run go through the GitLab Dependency Firewall. (BETA)
    gradle <gradle args>  Run Gradle through the GitLab Dependency Firewall. (BETA)
    maven <mvn args>      Run Maven through the GitLab Dependency Firewall. (BETA)
    npm <npm args>        Run npm through the GitLab Dependency Firewall. (BETA)
    package <purl>        Check a package against the GitLab Dependency Firewall. (BETA)
    pip <pip args>        Run Pip through the GitLab Dependency Firewall. (BETA)
    pipenv <pipenv args>  Run Pipenv through the GitLab Dependency Firewall. (BETA)
    pnpm <pnpm args>      Run pnpm through the GitLab Dependency Firewall. (BETA)
    poetry <poetry args>  Run Poetry through the GitLab Dependency Firewall. (BETA)
    twine <twine args>    Run Twine through the GitLab Dependency Firewall. (BETA)
    uv <uv args>          Run uv through the GitLab Dependency Firewall. (BETA)
    yarn <yarn args>      Run Yarn through the GitLab Dependency Firewall. (BETA)

  FLAGS

    -h --help             Show help for this command.

````

## dependency-firewall package

<!-- help-capture: 519ea19f7:dbde48612df4 -->

```text

  Check a single package coordinate against the GitLab Dependency Firewall policy for the current project and report the
  outcome (allow, warning, blocked). No package manager binary is required.

  Supported package URL (PURL) types are `npm`, `pypi`, `maven`, `gem`, `cargo`, and `golang`. The PURL must include a
  version, for example `pkg:npm/left-pad@1.3.0`. For `golang`, the module path keeps its case, for example
  `pkg:golang/github.com/BurntSushi/toml@v1.4.0`.

  An allowed package prints one line, for example, `left-pad@1.3.0: allowed by the Dependency Firewall.` A warned or
  blocked package prints the same summary as the package manager commands.

  This command does not write to the CI log at `.gitlab/df/ci-log.json`, so `glab dependency-firewall ci-summary` does
  not include its result.

  Exit codes:

  | Exit code | Meaning |
  |-----------|---------|
  | `0` | Allowed or warned, or the Dependency Firewall is not evaluating the project. |
  | `1` | The PURL is invalid or has no version, the project or credentials can't be resolved, or the request to GitLab
  failed. |
  | `3` | Blocked. |

  An exit code of `0` does not always mean GitLab checked the package. If the Dependency Firewall is not evaluating the
  project, the command prints a line that ends with `the Dependency Firewall is not evaluating this project; allowing.`

  Unlike the package manager commands, this command does not block the package when the request to GitLab fails. It
  exits with `1` instead.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall package <purl> [--flags]

  EXAMPLES

    # Check an npm package version
    glab dependency-firewall package pkg:npm/left-pad@1.3.0

    # Check a PyPI package version
    glab dependency-firewall package pkg:pypi/requests@2.31.0

    # Check a Maven package version
    glab dependency-firewall package pkg:maven/org.slf4j/slf4j-api@2.0.13

    # Check a RubyGems package version
    glab dependency-firewall package pkg:gem/rails@7.1.3

    # Check a Cargo package version
    glab dependency-firewall package pkg:cargo/serde@1.0.197

    # Check a Go module version
    glab dependency-firewall package pkg:golang/github.com/pkg/errors@v0.9.1

  FLAGS

    -h --help  Show help for this command.

```

## dependency-firewall bundle

<!-- help-capture: 9b430a11f:774d25d5bb73 -->

```text

  Run the Bundler binary (`bundle`) through the GitLab Dependency Firewall. The command checks each package download and
  upload against the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  When a bundle is already vendored, Bundler installs from `vendor/bundle/` and the firewall does not check those
  packages. Clear that directory, or run `bundle install --force`, to check them again.

  All arguments are forwarded to `bundle` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall bundle <bundle args> [--flags]

  EXAMPLES

    # Install dependencies through the Dependency Firewall
    glab dependency-firewall bundle install

    # Update dependencies through the Dependency Firewall
    glab dependency-firewall bundle update

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.

```

## dependency-firewall gem

<!-- help-capture: 9b430a11f:40920e94d79e -->

```text

  Run the gem binary through the GitLab Dependency Firewall. The command checks each package download and upload against
  the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your configured sources, and does not modify `~/.gemrc` or your sources.

  All arguments are forwarded to `gem` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall gem <gem args> [--flags]

  EXAMPLES

    # Install a package through the Dependency Firewall
    glab dependency-firewall gem install rake

    # Download a package without installing it through the Dependency Firewall
    glab dependency-firewall gem fetch rake

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.

```

## dependency-firewall go

Alias path: `glab help df go` (same captured help).

<!-- help-capture: 9b430a11f:a36f348fb1bc -->

```text

  Run the go binary through the GitLab Dependency Firewall. The command checks each module download against the policy
  for the current project, refuses blocked modules, and summarizes the results after the run.

  Module downloads go through a Go module proxy that the command starts on `127.0.0.1` for the run. No certificate is
  involved, so your system trust store is not changed.

  For the run, `GOPROXY` points at that proxy, `GONOPROXY` is `none`, and `GO111MODULE` is `on`, so every module
  download is checked. Private modules matched by `GOPRIVATE` are also checked, then fetched the way your configuration
  fetches them.

  If you set `GOPROXY=off`, the command keeps it.

  Allowed modules are downloaded through your configured `GOPROXY`, from the environment or the `go env` file, in list
  order and with its fallbacks. Credentials for that proxy come from your `.netrc` file, `GOAUTH`, or the URL itself. A
  `GOSUMDB` with its own URL is reached through the proxy the command starts; credentials for that URL must be in the
  URL itself, because `.netrc` and `GOAUTH` apply only to `GOPROXY`.

  The command checks only modules that `go` downloads during the run:

  - Modules already in your module cache are not checked. In CI, point `GOMODCACHE` at an empty directory to check every
  module.
  - Vendored code and `replace` directives that point at a local path are not checked.
  - Go toolchain downloads are not checked by policy. `go` verifies them against the checksum database.

  Module paths and versions, including private ones, are sent to the policy API and written to `.gitlab/df/ci-log.json`.
  CI jobs that upload that file publish them with the job's artifacts.

  Tests that make HTTPS requests can fail certificate checks under this command. Run `go test` outside the firewall if
  your tests reach the network.

  All arguments are forwarded to `go` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall go <go args> [--flags]

  EXAMPLES

    # Download modules through the Dependency Firewall
    glab dependency-firewall go mod download

    # Add a dependency, checking it against the policy first
    glab dependency-firewall go get github.com/pkg/errors@v0.9.1

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    NO_PROXY: hosts glab reaches directly instead of through HTTPS_PROXY.

```

## dependency-firewall gradle

<!-- help-capture: 9b430a11f:78bc85e01fd0 -->

```text

  Run the Gradle binary through the GitLab Dependency Firewall. The command checks each package download and upload
  against the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  The command runs `gradle` from your `PATH`. The Gradle Wrapper (`./gradlew`) is not supported.

  Gradle does not download artifacts already cached in `~/.gradle/caches/`, so the firewall does not check them. Clear
  the cache to check them again.

  All arguments are forwarded to `gradle` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall gradle <gradle args> [--flags]

  EXAMPLES

    # Build a project through the Dependency Firewall
    glab dependency-firewall gradle build

    # List dependencies through the Dependency Firewall
    glab dependency-firewall gradle dependencies

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.

```

## dependency-firewall maven

<!-- help-capture: 9b430a11f:cf57efccc5fa -->

```text

  Run the Maven binary (`mvn`) through the GitLab Dependency Firewall. The command checks each package download and
  upload against the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  The command checks `.jar`, `.pom`, `.aar`, and `.war` files, including timestamped snapshot files. It does not check
  checksum and signature files (`.md5`, `.sha1`, `.sha256`, `.sha512`, and `.asc`).

  The command runs `mvn` from your `PATH`. The Maven Wrapper (`./mvnw`) is not supported.

  Maven does not download artifacts already cached in `~/.m2/repository/`, so the firewall does not check them. Clear
  the cache to check them again.

  All arguments are forwarded to `mvn` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall maven <mvn args> [--flags]

  EXAMPLES

    # Build a project through the Dependency Firewall
    glab dependency-firewall maven verify

    # Resolve dependencies through the Dependency Firewall
    glab dependency-firewall maven dependency:resolve

    # Deploy a project through the Dependency Firewall
    glab dependency-firewall maven deploy

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.

```

## dependency-firewall npm

<!-- help-capture: 9b430a11f:fc3f721ce780 -->

```text

  Run the npm binary through the GitLab Dependency Firewall. The command checks each package download and upload against
  the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  All arguments are forwarded to npm verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall npm <npm args> [--flags]

  EXAMPLES

    # Install dependencies through the Dependency Firewall
    glab dependency-firewall npm install

    # Install a package through the Dependency Firewall
    glab dependency-firewall npm install left-pad

    # Clean install from the lockfile through the Dependency Firewall
    glab dependency-firewall npm ci

    # Publish a package through the Dependency Firewall
    glab dependency-firewall npm publish

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries, plain-HTTP registries included. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries when HTTPS_PROXY is unset.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.
    npm_config_https_proxy, npm_config_proxy: proxy settings for npm. glab reads them first, so the outbound proxy can differ from HTTPS_PROXY and HTTP_PROXY.

```

## dependency-firewall pip

<!-- help-capture: 9b430a11f:aeeaa01a5325 -->

```text

  Run the Pip binary through the GitLab Dependency Firewall. The command checks each package download and upload against
  the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  Package names are normalized as described in PEP 503, so `Flask_Login` and `flask-login` are treated as the same
  package.

  All arguments are forwarded to `pip` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall pip <pip args> [--flags]

  EXAMPLES

    # Install a package through the Dependency Firewall
    glab dependency-firewall pip install requests

    # Install from a requirements file through the Dependency Firewall
    glab dependency-firewall pip install -r requirements.txt

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.
    PIP_PROXY: proxy setting for pip. glab reads it first, so the outbound proxy can differ from HTTPS_PROXY and HTTP_PROXY.

```

## dependency-firewall pipenv

<!-- help-capture: 9b430a11f:874eeeaa8542 -->

```text

  Run the Pipenv binary through the GitLab Dependency Firewall. The command checks each package download and upload
  against the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  Package names are normalized as described in PEP 503, so `Flask_Login` and `flask-login` are treated as the same
  package.

  All arguments are forwarded to `pipenv` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall pipenv <pipenv args> [--flags]

  EXAMPLES

    # Install a package through the Dependency Firewall
    glab dependency-firewall pipenv install requests

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.
    PIP_PROXY: proxy setting for pipenv. glab reads it first, so the outbound proxy can differ from HTTPS_PROXY and HTTP_PROXY.

```

## dependency-firewall pnpm

<!-- help-capture: 9b430a11f:b76c6b65b028 -->

```text

  Run the pnpm binary through the GitLab Dependency Firewall. The command checks each package download and upload
  against the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  All arguments are forwarded to `pnpm` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall pnpm <pnpm args> [--flags]

  EXAMPLES

    # Install dependencies through the Dependency Firewall
    glab dependency-firewall pnpm install

    # Add a package through the Dependency Firewall
    glab dependency-firewall pnpm add left-pad

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries, plain-HTTP registries included. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries when HTTPS_PROXY is unset.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.
    npm_config_https_proxy, npm_config_proxy: proxy settings for pnpm. glab reads them first, so the outbound proxy can differ from HTTPS_PROXY and HTTP_PROXY.

```

## dependency-firewall poetry

<!-- help-capture: 9b430a11f:b9d7ec6e2037 -->

```text

  Run the Poetry binary through the GitLab Dependency Firewall. The command checks each package download and upload
  against the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  Package names are normalized as described in PEP 503, so `Flask_Login` and `flask-login` are treated as the same
  package.

  All arguments are forwarded to `poetry` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall poetry <poetry args> [--flags]

  EXAMPLES

    # Add a package through the Dependency Firewall
    glab dependency-firewall poetry add requests

    # Install dependencies through the Dependency Firewall
    glab dependency-firewall poetry install

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.

```

## dependency-firewall twine

<!-- help-capture: 9b430a11f:0fad828764cc -->

```text

  Run the Twine binary through the GitLab Dependency Firewall. The command checks each package download and upload
  against the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  Package names are normalized as described in PEP 503, so `Flask_Login` and `flask-login` are treated as the same
  package.

  All arguments are forwarded to `twine` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall twine <twine args> [--flags]

  EXAMPLES

    # Upload a package through the Dependency Firewall
    glab dependency-firewall twine upload dist/*

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.

```

## dependency-firewall uv

<!-- help-capture: 9b430a11f:768c3ea273f8 -->

```text

  Run the uv binary through the GitLab Dependency Firewall. The command checks each package download and upload against
  the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  Package names are normalized as described in PEP 503, so `Flask_Login` and `flask-login` are treated as the same
  package.

  All arguments are forwarded to `uv` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall uv <uv args> [--flags]

  EXAMPLES

    # Install a package through the Dependency Firewall
    glab dependency-firewall uv pip install requests

    # Sync the project environment through the Dependency Firewall
    glab dependency-firewall uv sync

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.

```

## dependency-firewall yarn

<!-- help-capture: 9b430a11f:c1f3daec4580 -->

```text

  Run the yarn binary through the GitLab Dependency Firewall. The command checks each package download and upload
  against the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  This command requires Yarn 3.2 or later, or Yarn Classic (1.x). It refuses Yarn 2.x through 3.1, because those
  versions cannot stop a `.yarnrc.yml` file from routing registry traffic around the firewall. During the run, Yarn
  ignores per-host `networkSettings` from every `.yarnrc.yml` file, so every request goes through the firewall.

  All arguments are forwarded to `yarn` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall yarn <yarn args> [--flags]

  EXAMPLES

    # Install dependencies through the Dependency Firewall
    glab dependency-firewall yarn install

    # Add a package through the Dependency Firewall
    glab dependency-firewall yarn add left-pad

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.
    YARN_HTTPS_PROXY, npm_config_https_proxy, npm_config_proxy: proxy settings for yarn. glab reads them first, so the outbound proxy can differ from HTTPS_PROXY and HTTP_PROXY.

```

## dependency-firewall ci-summary

<!-- help-capture: 519ea19f7:96d698741e55 -->

```text

  Read `.gitlab/df/ci-log.json` and print blocked and flagged packages
  recorded during a `glab dependency-firewall` run.

  The log is read from the current working directory. Run this command from
  the same directory as the `glab dependency-firewall` run that wrote the
  log, otherwise no activity is reported.

  To fail a CI/CD job when any package was blocked, run this command as the
  last command in `script`. This catches a block even when a package
  manager continues after a refused download. In `after_script`, the
  command prints the report but can't fail the job, because GitLab ignores
  `after_script` exit codes.

  ```yaml
  install:
    variables:
      GLAB_ENABLE_CI_AUTOLOGIN: "true"
    script:
      - glab dependency-firewall npm ci
      - glab dependency-firewall pip install -r requirements.txt
      - glab dependency-firewall ci-summary
  ```

  Entries accumulate across runs, and the command never clears them. A block
  from an earlier run keeps the command exiting with `3` until you delete
  `.gitlab/df/ci-log.json`.

  | Exit code | Meaning |
  |-----------|---------|
  | `0` | No blocked entries in the log (allow-only or warnings). |
  | `1` | The log could not be read. |
  | `3` | At least one entry in the log is blocked. |

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall ci-summary [--flags]

  EXAMPLES

    # Show blocked and flagged packages from the last firewall run
    glab dependency-firewall ci-summary

  FLAGS

    -h --help  Show help for this command.

```


## dependency-firewall cargo

<!-- help-capture: 9b430a11f:71fc6a46dda0 -->

```text

  Run the Cargo binary through the GitLab Dependency Firewall. The command checks each package download and upload
  against the policy for the current project, refuses blocked packages, and summarizes the results after the run.

  The command uses your package manager's registry or index configuration, and does not modify it.

  All arguments are forwarded to `cargo` verbatim.

  This feature is in beta and might not be ready for production use.
  It might be unstable and breaking changes can occur outside of major releases.
  For more information, see
  https://docs.gitlab.com/policy/development_stages_support/.


  USAGE

    glab dependency-firewall cargo <cargo args> [--flags]

  EXAMPLES

    # Fetch dependencies through the Dependency Firewall
    glab dependency-firewall cargo fetch

  FLAGS

    -h --help  Show help for this command.

  ENVIRONMENT VARIABLES

    HTTPS_PROXY: outbound proxy glab uses to reach package registries. Credentials in the URL are sent to the proxy.
    HTTP_PROXY: outbound proxy for plain-HTTP registries. When it's unset, glab uses HTTPS_PROXY.
    NO_PROXY: hosts glab reaches directly instead of through an outbound proxy.
    CARGO_HTTP_PROXY: proxy setting for cargo. glab reads it first, so the outbound proxy can differ from HTTPS_PROXY and HTTP_PROXY.

```
