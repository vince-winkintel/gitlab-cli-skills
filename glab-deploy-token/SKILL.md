---
name: glab-deploy-token
description: Use when inspecting, creating, or deleting GitLab project or group deploy tokens, including instance-wide audits, metadata, active inventory, expiry, scopes, and one-time secret handling. Use glab-token for personal, project, or group access-token rotation.
---

# glab deploy-token

Historical captured help and immutable provenance: [command reference](references/help-206ebab4f.md). Older [command captures](references/commands.md) retain their original provenance and describe earlier interfaces.

Manage deploy-token metadata and explicitly approved creation or deletion for a project or group. Deploy tokens authenticate with a username/token pair and are separate from personal, project, and group access tokens.

## Group selectors and token status

Verified against glab v1.134.0 source; this clarification does not raise the commands' earlier compatibility minima. This is a source-backed summary, not a new binary help capture. Historical help retains its original version and normalization.

`get --group` and `list --group` accept a numeric group ID or full group path. `GITLAB_GROUP` supplies the default group only when an explicit `--group` or `--repo` does not take precedence; `list --instance` ignores it. This is documentation clarification, not a new scope or hostname flag. UI-revoked tokens remain visible as revoked, whereas REST-deleted tokens disappear. `--active` excludes both revoked and expired entries; use the full inventory when verifying an approved deletion. Existing token values cannot be recovered by these metadata reads.

Source: [get.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/deploy-token/get/get.go), [list.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/deploy-token/list/list.go), [envvars.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/config/envvars.go).

## Instance inventory

`list --instance` (`-i`) inventories every deploy token on the resolved GitLab instance and requires administrator access. It is mutually exclusive with `--repo` and `--group`, and ignores `GITLAB_GROUP`. Confirm the effective host independently: a checkout can still supply the API host, and `--instance` is not a hostname selector. Pagination, `--active`, and metadata-only JSON apply; this does not reveal existing token values or enable instance-scoped create/get/delete. Approve the broader audit scope before reading an instance-wide inventory.

## Inspect metadata

`list` (alias `ls`) collects all API pages; `--active` filters out both revoked and expired tokens. `get <token-id>` selects one numeric ID from the inventory. Both commands clear the token value before JSON serialization; text output contains metadata only. Neither recovers a secret. `--output json` and `--jq` support structured metadata selection.

```bash
# Credential-free discovery
glab deploy-token --help
glab deploy-token create --help
glab deploy-token get --help
glab deploy-token delete --help
```

For project/group operations, always select a nonempty explicit `--repo <project-path-or-URL>` or `--group <group-id-or-path>` for reads, creation, and deletion; these flags are mutually exclusive. Without either flag, `GITLAB_GROUP` selects group scope even inside a project checkout. An explicit `--repo` suppresses that environment fallback; an explicit `--group` selects that group instead. A checkout alone does not guarantee project scope.

Confirm the exact host, project/group, and actor before approving any operation. A full project URL pins the repository host. For group scope, a resolvable checkout can still determine the API host; outside a checkout, default/environment host selection applies. Review any configured API-host routing too. `--group` selects a group, not a host; do not assume it changes the host or that a default host overrides a checkout.

After approval for authenticated metadata reads on the selected host and targets:

```bash
# Project inventory and one numeric ID from that inventory
glab deploy-token list --repo https://gitlab.example.com/group/project --active --output json
glab deploy-token get 42 --repo https://gitlab.example.com/group/project --output json

# Group reads: first verify the resolved host as described above
glab deploy-token list --group group/subgroup --active --output json
glab deploy-token get 42 --group group/subgroup --output json
```

## Create with a protected secret handoff

`create <name>` requires at least one `--scope` (`-S`), repeated or comma-separated. The server validates granted scopes. `--username` defaults to `gitlab+deploy-token-<id>`; `--expires-at` (`-E`) accepts YYYY-MM-DD at midnight UTC or an RFC 3339 timestamp. Omitting expiry creates a non-expiring token. Prefer the minimum approved scopes and a bounded expiry. The special name `gitlab-deploy-token` can expose the pair to CI/CD as `CI_DEPLOY_USER` and `CI_DEPLOY_PASSWORD`; approve that distribution scope too.

Creation has no confirmation prompt and prints the one-time secret in both text and JSON output. Before creation, obtain explicit approval for the host, project/group, actor, name, scopes, expiry, username, and secret destination. Arrange a trusted operator-controlled secret-manager handoff that keeps both output streams out of agent tool results, terminal recording, shell tracing, logs, artifacts, and repository files. If that path is unavailable, stop after help inspection and let the operator perform the approved creation privately. Never run creation as a connectivity test, echo a secret, put it in command arguments, or collect it into a task report.

Conceptual syntax only: `glab deploy-token create <name> --scope <approved-scope> --expires-at <approved-expiry> --repo https://<approved-host>/<project-path>`. The resulting `<deploy-username>` and `<deploy-token-secret>` are placeholders, not values to substitute into task output. The exact upstream help includes examples that print secrets; those are reference output, not permission to execute them. A lost secret cannot be retrieved with `get`; approve a separate credential replacement and dependent-system update instead of silently creating another token. This command group does not expose revoke or rotate.

## Delete after approval and verify without secrets

`delete <token-id>` (alias `del`) permanently removes the selected deploy token and immediately breaks anything authenticating with it. This differs from the GitLab UI's revoke action: revoked tokens remain listed, while deleted tokens disappear. There is no CLI revoke or rotate operation.

First obtain approval for metadata reads and inspect the numeric ID using `list`/`get` on the explicit project or group. Confirm the host, actor, scope, token metadata, dependent systems, and any separately approved replacement before obtaining explicit deletion approval. Apply the same host-routing and `GITLAB_GROUP` precautions described above. Interactive deletion prompts; non-interactive deletion requires `--yes`. That flag skips the prompt, not the approval requirement.

```bash
# Only after approval for this exact project, token ID, and impact
glab deploy-token delete 42 --repo https://gitlab.example.com/group/project --yes

# Group alternative: verify the resolved API host first and approve this target separately
glab deploy-token delete 42 --group group/subgroup --yes
```

After an approved deletion, rerun the full metadata `list` with the same explicit target and confirm that ID is absent. Do not use `--active` for this check: expired or revoked tokens are also absent from active-only output. A failed read does not prove deletion. Never verify by authenticating with the secret, printing credentials, or automatically creating a replacement.

See [historical captured help](references/help-206ebab4f.md) for complete captured parent, create, get, list, and delete help.
