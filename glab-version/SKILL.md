---
name: glab-version
description: Display glab CLI version information and build details. Use when checking installed glab version or troubleshooting installation issues. Triggers on version, glab version, check version, CLI version.
---

# glab version

## Source-backed v1.140.0 guidance

Use [glab-analytics](../glab-analytics/SKILL.md) for experimental GLQL queries (GitLab 18.7+, analytics mode 19.1+), first-page limits and scope selection. The issue/MR skills cover note URL targets and unchanged-editor writes; token/variable skills cover rotation into an existing `*`-scope variable; stack covers last-branch save checks and MR retargeting. Auth/Artifact Central cover Docker job-token reuse and strict attribution, config covers ignored local-host warnings, and Dependency Firewall covers the new package-manager job scope, trust and pause reporting. Earlier feature minima remain in their sections; historical help is unchanged and is not v1.140.0 binary verification.


Source (glab v1.140.0): [root.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/root.go), [query.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/analytics/query/query.go).



## Source-backed v1.139.0 command and output summary

Use the stable `glab-artifact-registry` skill for canonical `glab artifact-central` / `glab ac`, deprecated legacy aliases, Go publishing and Docker job-cache limitations. Use `glab-runner` for `runner create` and its one-time secret output; `glab-api` for raw API `--jq`; `glab-config` for global-only host settings; `glab-dependency-firewall` for Maven job routing/non-package relay; and `glab-govern` for Minder approval metadata and inactive spool groundwork. These are authored source-backed summaries, not manufactured help captures. No new root-wide `--jq` or publishing flag is added: flags belong to the relevant commands.

Positive integer `COLUMNS` (trimmed) overrides detected table width, including piped output; invalid/zero/negative values fall back to terminal detection then 80 columns. Startup config-read errors exit 1. For operations across projects, pass explicit `--repo` on supported commands and approve the full host/project target. Earlier feature minima and all historical captures remain scoped to their original releases.

Source: [root.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/root.go), [terminal.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/iostreams/terminal.go), [iostreams.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/iostreams/iostreams.go), [main.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/cmd/glab/main.go), [SKILL.md](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/skills/bundled/assets/glab/SKILL.md).


## Overview

```

  Show version information for glab.                                                                                    
         
  USAGE  
         
    glab version [--flags]  
         
  FLAGS  
         
    -h --help  Show help for this command.
```

## Quick start

```bash
glab version --help
```

## Subcommands

This command has no subcommands.