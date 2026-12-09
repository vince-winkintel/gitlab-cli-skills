---
name: glab-variable
description: Manage CI/CD variables at project and group level including create, update, import, export, list, and delete operations. Use when setting environment variables for pipelines, managing secrets, migrating variables, or configuring CI/CD variables. Triggers on variable, CI variable, environment variable, secrets, variable import, CI/CD config.
---

# glab variable

Historical complete help: [v1.135.0 parent, subcommand and alias captures](references/help-97b6c4d83.md). Historical captures below retain their original provenance.

Historical captured help and immutable provenance: [command reference](references/help-206ebab4f.md). Older [command captures](references/commands.md) retain their original provenance and describe earlier interfaces.

> **Help provenance — capture key `206ebab4f`:** official macOS arm64 release binary, source commit `206ebab4fc3fa590b720d2885ac890c195c46650`; binary archive SHA-256 `905271694af2dd68cc254d9a2f3dae80036e5c752a82ea16dec5220f4bff1de7`. Applies only to adjacent `206ebab4f` markers; complete binary stdout is preserved except trailing spaces/tabs. Historical references retain their own provenance. This attribution is kept inline for single-file exports that omit references and VERSION.

## Scoped group updates and deletes

For group variables, `update` and `delete` send `--scope` as an exact environment-scope filter; the default is `*`. Group environment scopes require Premium/Ultimate. A scope such as `review/*` names that stored scope; it is not permission to mutate every matching variable. Group update first reads the requested key/scope and refuses a missing or mismatched scope, preventing a mistyped scope from changing another definition. Delete sends the same exact-scope filter to the API. Obtain explicit user authorization for the host, group, key, exact scope, and intended change/deletion; retain protected value input and never print secret values during verification.

## Inherited reads and partial updates

`variable get KEY --inherited` tries the selected project or group, then parent groups closest first, then instance variables. Missing or unreadable levels (404/401/403) are skipped; other failures are returned. `--scope` filters project/group variables, but not instance variables. This is a lookup of stored definitions, not a full simulation of every CI variable precedence rule. Both text and JSON output can expose secret values; send them only to an approved consumer.

`variable update` preserves optional attributes unless supplied. Omitted `--protected`, `--masked`, `--raw`, `--type`, and `--description` retain their existing values. Use an explicit boolean such as `--protected=false` only when that policy change is approved. The value is still supplied positionally, through `--value`, or from stdin; do not invoke this as a metadata-only update with empty stdin, which can replace the value with an empty string. `--scope` retains its existing targeting behavior.

## Overview

<!-- help-capture: 206ebab4f:0e323ff1e4fd -->

```text

  Variables store configuration and secrets used by CI/CD pipelines.

  Each subcommand acts on the current project by default. Use
  `--group` to manage a group's variables instead.


  USAGE

    glab variable [command] [--flags]

  COMMANDS

    delete <key> [--flags]          Delete a variable for a project or group.
    export [--flags]                Export variables from a project or group.
    get <key> [--flags]             Get a variable for a project or group.
    import [--flags]                Import variables from a JSON file or standard input.
    list [--flags]                  List variables for a project or group.
    set <key> <value> [--flags]     Create a new variable for a project or group.
    update <key> <value> [--flags]  Update an existing variable for a project or group.

  FLAGS

    -h --help                       Show help for this command.
    -R --repo                       Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## Quick start

```bash
glab variable --help
```

## Shell export formats

With glab v1.135.0+, project and group `export --output env` and `--output export` use literal shell quoting. Values containing anything outside ASCII letters/digits and `_./-` are single-quoted, with quote/backslash handling for POSIX shells and fish. Empty strings, newlines and shell substitutions remain data. Selected keys are validated before any assignments are printed: they must also be valid shell names (`[A-Za-z_][A-Za-z0-9_]*`); a GitLab-valid leading digit is rejected. Use JSON for keys not representable as shell assignments.

`env` means shell-source syntax, not Docker `--env-file` or systemd EnvironmentFile syntax: those consumers can retain quotes or split multiline values differently. Do not automatically evaluate or source an export. Quoting prevents value expansion during assignment but does not make variables such as PATH, BASH_ENV or LD_PRELOAD trustworthy; they affect later execution. Approve the project/group maintainers, destination and use, and keep exports private. JSON remains the default and the import interchange format. Older captured export help predates these quoting rules.

Source: [export.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/commands/variable/export/export.go), [shellquote.go](https://gitlab.com/gitlab-org/cli/-/blob/97b6c4d8327a8c49a4059d71a4a8fff8c78bec5f/internal/text/shellquote.go).

## Export and import variables

`glab variable import` consumes the same JSON array shape emitted by `glab variable export --output json`. It reads standard input by default or a file passed with `--input-file` / `-i`.

```bash
# Preview and preserve an export before importing it elsewhere
glab variable export --output json > variables.json
glab variable import --input-file variables.json -R group/target-project

# Pipe between groups
glab variable export --group source-group |
  glab variable import --group target-group

# Continue when target variables already exist
glab variable import --input-file variables.json --skip-existing
```

Import stops when a target variable already exists unless `--skip-existing` is set. Hidden variable values are omitted from exports, so those entries are skipped with a warning during import; recreate their values explicitly with `glab variable set --hidden` from an approved secret source. Treat export files as sensitive, keep them out of version control, and verify the target project or group before importing.

## Masked and hidden group variables

`glab variable set` now sends `--masked` and `--hidden` correctly for group-level variables. Use explicit flags, verify the target group, and never print the value during confirmation:

```bash
glab variable set DEPLOY_TOKEN "$DEPLOY_TOKEN" \
  --group group/subgroup \
  --masked \
  --hidden \
  --protected

# Inspect only approved metadata; the raw JSON includes the value
glab variable get DEPLOY_TOKEN --group group/subgroup --output json \
  --jq '{key, protected, masked, hidden, environment_scope}'
```

Masking and hiding are server-enforced properties, not substitutes for least privilege or rotation. If GitLab rejects a value because it does not satisfy masking rules, do not weaken the setting silently; fix the value format or get explicit operator approval for a different policy.

## Subcommands

See [complete v1.135.0 command help](references/help-97b6c4d83.md) for the newest retained captured `--help` output, including shell export formats. This is a historical capture, not binary verification for any later release. Earlier captures remain in [the 206ebab4f help](references/help-206ebab4f.md) and [the historical command reference](references/commands.md).
