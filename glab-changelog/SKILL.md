---
name: glab-changelog
description: Generate changelogs from GitLab releases, tags, and commits. Use when creating release notes, generating changelog files, or documenting version history. Triggers on changelog, release notes, version history, generate changelog.
---

# glab changelog


## First release without tags

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

When `--from` is omitted and GitLab responds with HTTP 422, `changelog generate` can retry using the local root commit only if the checkout has no tags, is not shallow, and neither `--repo` nor `GITLAB_REPO` overrides the project. Other status codes do not trigger this retry; the implementation does not inspect the 422 message. The root commit is still excluded because `--from` is exclusive. Supply `--version 1.0.0` for a first release: automatic version discovery still uses local `git describe` and needs a tag. Use explicit `--from`/`--to` for a reviewed range rather than assuming this includes the root commit itself.

Source: [changelog_generate.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/changelog/generate/changelog_generate.go), [git.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/git/git.go).

## Overview

```

  Interact with the changelog API.                                                                                      
         
  USAGE  
         
    glab changelog <command> [command] [--flags]  
            
  COMMANDS  
            
    generate [--flags]  Generate a changelog for the repository or project.
         
  FLAGS  
         
    -h --help           Show help for this command.
```

## Quick start

```bash
glab changelog --help
```

## Subcommands

See [references/commands.md](references/commands.md) for full `--help` output.
