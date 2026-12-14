---
name: glab-version
description: Display glab CLI version information and build details. Use when checking installed glab version or troubleshooting installation issues. Triggers on version, glab version, check version, CLI version.
---

# glab version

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