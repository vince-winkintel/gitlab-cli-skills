# glab changelog help

## First release without tags

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

When `--from` is omitted and GitLab responds with HTTP 422, `changelog generate` can retry using the local root commit only if the checkout has no tags, is not shallow, and neither `--repo` nor `GITLAB_REPO` overrides the project. Other status codes do not trigger this retry; the implementation does not inspect the 422 message. The root commit is still excluded because `--from` is exclusive. Supply `--version 1.0.0` for a first release: automatic version discovery still uses local `git describe` and needs a tag. Use explicit `--from`/`--to` for a reviewed range rather than assuming this includes the root commit itself.

Source: [changelog_generate.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/changelog/generate/changelog_generate.go), [git.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/git/git.go).


> Help output captured from `glab changelog --help`.

```

  Interact with the changelog API.                                                                                      
         
  USAGE  
         
    glab changelog <command> [command] [--flags]  
            
  COMMANDS  
            
    generate [--flags]  Generate a changelog for the repository or project.
         
  FLAGS  
         
    -h --help           Show help for this command.
```

## changelog generate

```

  Generate a changelog for the repository or project.                                                                   
         
  USAGE  
         
    glab changelog generate [--flags]  
            
  EXAMPLES  
            
    # Generate a changelog             
    $ glab changelog generate          
         
  FLAGS  
         
    --config-file  Path of the changelog configuration file in the project's Git repository. Defaults to '.gitlab/changelog_config.yml'.
    --date         Date and time of the release. Uses ISO 8601 (`2016-03-11T03:45:40Z`) format. Defaults to the current time.
    --from         Start of the range of commits (as a SHA) to use when generating the changelog. This commit itself isn't included in the list.
    -h --help      Show help for this command.
    --to           End of the range of commits (as a SHA) to use when generating the changelog. This commit is included in the list. Defaults to the HEAD of the project's default branch.
    --trailer      The Git trailer to use for including commits. Defaults to 'Changelog'.
    -v --version   Version to generate the changelog for. Must follow semantic versioning. Defaults to the version of the local checkout, like using 'git describe'.
```

