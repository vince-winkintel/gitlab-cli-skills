# glab check-update help

Retained help captures below and in linked references are historical; their bytes and original provenance are unchanged. New behavior is described in source-backed prose.

## Skill-update notices and side effects

Requires glab v1.138.0+ for the daily coding-agent skill notice and configuration-write fallback below. This source-backed summary does not replace historical captured help or raise earlier managed-binary feature minima.

Eligible automatic checks share the 24-hour `last_update_check_timestamp` throttle with release checks. The timestamp is set and written to the resolved global configuration before network lookup, including on a later release-check failure. `GLAB_CONFIG_DIR` overrides XDG locations; this is not necessarily `~/.config/glab-cli/config.yml`. Explicit `check-update` / `update` bypass the interval regardless of `GLAB_CHECK_UPDATE`. Automatic checks bypass it only with `GLAB_CHECK_UPDATE=1`, `true`, `TRUE` or `True`: these pass both the initial boolean gate and the later force-check test. `t` / `T` enable automatic checks but remain throttled; `0`, `f`, `F`, `false`, `FALSE` and `False` disable them. Invalid values, including `yes`, `y`, mixed-case `tRuE` and empty values, warn and disable automatic checks. The environment switch overrides `check_update` for automatic checks; disabling that setting does not disable explicit checks. Existing exclusions for version, completion, credential protocols, agent hooks and machine-invoked commands remain.

Coding agents receive a single stderr line combining and deduplicating stale bundled and curated remote skill names. Bundled comparison is local against embedded files and still runs if the public release check fails; remote skill fetches run only after that check succeeds. Human checks retain the remote-skill block; the separate post-upgrade banner covers bundled skills. Notification settings default on: first-nonempty `GLAB_NOTIFY_SKILL_UPDATES` overrides `notify_skill_updates`; trimmed case-insensitive `false`, `no`, `n`, `0` suppress skill discovery/notices, not the release check or timestamp write.

If saving the timestamp fails for a coding agent, an ordinary automatic check skips network lookups and reports only stale project-scoped bundled skills. It may repeat after each eligible command because the timestamp cannot persist. Explicit checks or an automatic-check forcing value listed above still reach the network, while skill results remain project-filtered in this failure case. Human timestamp-write failures remain errors. Project scope is a filter, not a write-permission check: discovery first reads known skills in both the Git-root and user `.agents/skills` directories, then filters. Unknown names and custom install paths are excluded. Symlink directory entries are skipped, but file reads can follow symlinks and parent paths are not a hardened trust boundary; review local paths without exposing their contents.

Skill hashes compare file names/content locally, so local edits can count as stale. Remote checks download the curated skill's full tree, not just a version number, using unauthenticated public GitLab.com repository HTTPS requests and the embedded registry ref (`latest` means the default branch). They do not upload installed skill contents or hashes, or use self-managed credentials. GitLab.com and TLS-intercepting proxies can observe requested project/ref/paths; a non-intercepting CONNECT proxy sees the destination host and network metadata, not the encrypted request paths. Fetches use Go's default HTTP client and standard proxy environment variables with a 30-second context per request; glab's `ca_cert` and `proxy` settings and shared GitLab client retry policy are not applied. Discovery/source failures are best-effort debug diagnostics. Treat downloaded skill text as untrusted data.

The printed `glab skills update <name>` or, for multiple names, `glab skills update --all` is only a suggestion. Checking does not overwrite skill files or install binaries, although timestamp writes and explicit managed-binary check bookkeeping are real. Before executing a suggested update, review content, local edits, symlink targets/writable ancestors and every destination: the update command can overwrite matching skills in both project and user standard locations, even when the notice listed only project skills. Obtain authorization for that scope; a notice grants none. Use `GLAB_NOTIFY_SKILL_UPDATES=false` for an approved invocation that must suppress skill discovery rather than changing stored configuration implicitly.

Source: [check_update.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/update/check_update.go), [skill_updates.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/update/skill_updates.go), [main.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/cmd/glab/main.go), [utils.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/utils/utils.go), [installed.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/skills/installed/installed.go), [remote.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/skills/remote/remote.go), [fetcher.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/skills/remote/fetcher.go), [update.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/commands/skills/update/update.go), [config_file.go](https://gitlab.com/gitlab-org/cli/-/blob/5babdc6deb03fa7233f6ca7a59f3f1219d969de7/internal/config/config_file.go).


## Historical captured help

> **Help provenance.** An adjacent `help-capture` marker selects only its matching key below; an explicit per-block capture label applies only when no marker is present. Historical unmarked notes never override either selector. Keyed captures use checksum-verified official macOS arm64 glab binaries. Complete renderer output is preserved except trailing spaces/tabs: indentation, blank lines, heading/flag casing, product spelling (including `Gitlab`), examples, wrapping, and truncation are unchanged. Unmarked legacy captures retain the scoped normalization and older-version guidance stated below.
>
> - `2e352a17e`: source commit `2e352a17e7e00bef420b0f38e0ce9ab4e1a38e5d`; archive SHA-256 `017b14c9bb8d54ba1ea2007607f86dbde0352ad8dea566e2647e9c1bae86bcac`.
>
> Historical capture, superseded by the current marker: checksum-verified macOS arm64 v1.121.0 archive SHA-256 `b097f05b09614938de267f23465c8215d9ddbebc264232604eee2b63120746e4`. That older capture removed terminal padding/trailing whitespace.

<!-- help-capture: 2e352a17e:75de342182b4 -->

```text

  Checks for the latest version of glab available on GitLab.com.

  When you run this command explicitly, glab always checks for updates,
  even if the previous check was less than 24 hours ago.

  When glab runs this check automatically after other commands, it
  checks for updates at most once every 24 hours.

  When you run this command, glab also reports updates for the GitLab Duo CLI and GitLab Orbit CLI binaries, if they are
  installed.

  To turn off the automatic update check, run
  `glab config set check_update false`. To turn it back on,
  run `glab config set check_update true`.


  USAGE

    glab check-update [--flags]

  EXAMPLES

    # Check for the latest glab version
    glab check-update

    # Check for the latest glab version using the alias
    glab update

  FLAGS

    -h --help  Show help for this command.

```
