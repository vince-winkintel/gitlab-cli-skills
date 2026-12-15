```
   ____ _ _   _          _        ____ _     ___   ____  _    _ _ _     
  / ___(_) |_| |    __ _| |__    / ___| |   |_ _| / ___|| | _(_) | |___ 
 | |  _| | __| |   / _` | '_ \  | |   | |    | |  \___ \| |/ / | | / __|
 | |_| | | |_| |__| (_| | |_) | | |___| |___ | |   ___) |   <| | | \__ \
  \____|_|\__|_____\__,_|_.__/   \____|_____|___| |____/|_|\_\_|_|_|___/
                                                                        
```

# GitLab CLI Skills

A collection of skills for AI coding agents following the Agent Skills format. These skills enable AI agents to use the GitLab CLI (`glab`) effectively.

## Available Skills

### Available Skills

- [`gitlab-cli-skills`](./gitlab-cli-skills) — top-level overview, routing, and shared workflows
- [`glab-alias`](./glab-alias)
- [`glab-analytics`](./glab-analytics) — experimental GLQL queries and metrics
- [`glab-api`](./glab-api)
- [`glab-artifact-registry`](./glab-artifact-registry) — stable skill name for `glab artifact-central` (`ac`), Go publishing and legacy `artifact-registry` (`ar`)
- [`glab-attestation`](./glab-attestation)
- [`glab-auth`](./glab-auth)
- [`glab-autoflow`](./glab-autoflow) — Experimental GitLab Relay workflow start/get/send/cancel with protected token handoff
- [`glab-changelog`](./glab-changelog)
- [`glab-check-update`](./glab-check-update)
- [`glab-ci`](./glab-ci)
- [`glab-cluster`](./glab-cluster)
- [`glab-completion`](./glab-completion)
- [`glab-config`](./glab-config)
- [`glab-dependency-firewall`](./glab-dependency-firewall)
- [`glab-deploy-key`](./glab-deploy-key)
- [`glab-deploy-token`](./glab-deploy-token) — project/group metadata, approved creation with secret-safe handoff, and approved deletion
- [`glab-duo`](./glab-duo)
- [`glab-govern`](./glab-govern) — current `glab minder` and legacy `glab govern`
- [`glab-gpg-key`](./glab-gpg-key)
- [`glab-help`](./glab-help)
- [`glab-incident`](./glab-incident)
- [`glab-issue`](./glab-issue)
- [`glab-iteration`](./glab-iteration)
- [`glab-job`](./glab-job)
- [`glab-label`](./glab-label)
- [`glab-mcp`](./glab-mcp) — migration guidance for the removed command
- [`glab-milestone`](./glab-milestone)
- [`glab-mr`](./glab-mr)
- [`glab-opentofu`](./glab-opentofu)
- [`glab-orbit`](./glab-orbit)
- [`glab-release`](./glab-release)
- [`glab-repo`](./glab-repo)
- [`glab-schedule`](./glab-schedule)
- [`glab-securefile`](./glab-securefile)
- [`glab-security`](./glab-security)
- [`glab-service-account`](./glab-service-account) — Project/group service-account inventory and approved lifecycle changes
- [`glab-skills`](./glab-skills)
- [`glab-snippet`](./glab-snippet)
- [`glab-ssh-key`](./glab-ssh-key)
- [`glab-stack`](./glab-stack)
- [`glab-timelog`](./glab-timelog) — Project/group time-log reporting with user/date filters
- [`glab-todo`](./glab-todo)
- [`glab-token`](./glab-token)
- [`glab-user`](./glab-user)
- [`glab-variable`](./glab-variable)
- [`glab-version`](./glab-version)
- [`glab-workitems`](./glab-workitems)

## Installation

### OpenClaw / Agent Skills

This repository is a **collection** of skills: a top-level `gitlab-cli-skills`
overview plus 40+ standalone `glab-*` sub-skills, each in its own directory with
its own `SKILL.md`. `npx skills add` discovers all of them and lets you pick
which to install.

```bash
# List every skill in the repo (no install)
npx skills add vince-winkintel/gitlab-cli-skills --list

# Interactive picker (default)
npx skills add vince-winkintel/gitlab-cli-skills

# Install everything
npx skills add vince-winkintel/gitlab-cli-skills --all

# Install specific skills only
npx skills add vince-winkintel/gitlab-cli-skills --skill gitlab-cli-skills --skill glab-mr
```

### Claude.ai (Organization Skills)

Claude.ai requires a zip containing exactly one `SKILL.md`. Download the pre-built `claude-skill.zip` from the [latest release](https://github.com/vince-winkintel/gitlab-cli-skills/releases/latest) and upload it in your organization's **Settings → Custom Skills**.

The zip contains a single merged `SKILL.md` combining all 40+ sub-skills into one comprehensive glab reference.

**Build it yourself:**

```bash
bash scripts/build-claude-skill.sh
# Output: ./claude-skill.zip
```

### ClawHub

ClawHub gets a multi-file bundle: a routing `SKILL.md`, each `glab-*` sub-skill in its own directory, and the reference and script files they link to. Do not publish `claude-skill.zip` to ClawHub; its single merged file is too large for the security scanners to read in full.

```bash
bash scripts/build-clawhub-skill.sh
# Output: ./dist/clawhub/gitlab-cli-skills/
```

The build fails if any relative link does not resolve inside the bundle or any file exceeds the size budget (64 KiB per `SKILL.md`, 150 KiB for any other file). It copies only `.md`, `.sh`, `.py` and `.yml` files from directories that contain a `SKILL.md`, never follows symlinks, and does not publish anything. It works from a git clone or a release source archive.

## Usage

Skills are automatically activated when relevant tasks are detected. Example prompts:

- "Log into GitLab CLI"
- "Check glab auth status"
- "Configure GitLab Docker auth"

## Prerequisites

- GitLab CLI installed (`glab`)
- GitLab access token or browser auth

## Install glab (Homebrew)

```bash
brew install glab
```

## License

MIT

## Download History

[![Download History](https://skill-history.com/chart/vince-winkintel/gitlab-cli-skills.svg)](https://skill-history.com/vince-winkintel/gitlab-cli-skills)

Experimental GLQL analytics guidance (glab v1.140.0+) is available in [glab-analytics](glab-analytics/SKILL.md). Source-backed summaries retain older feature minima and historical captured help.
