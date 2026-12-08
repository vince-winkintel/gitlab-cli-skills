# glab repo help

## Repository resolution diagnostics

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

Commands requiring repository context suggest `-R` when run outside a Git repository. Only commands supporting the selector can operate that way; a suggestion does not create a checkout. Explicit URLs still select a host and must respect existing credential-trust rules. Minder folder discovery now uses the selected default remote, then upstream before origin, limited to authenticated hosts. MR creation can use an explicit repository as its source when the local remote is not a fork; see the MR skill before approving a push.

Source: [errors.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/cmdutils/errors.go), [factory.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/cmdutils/factory.go), [remote_resolver.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/cmdutils/remote_resolver.go), [resolver.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/glrepo/resolver.go), [project.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/internal/gaig/project.go).


## Complete listings and configured clone hosts

Requires glab v1.134.0 or later. This is a source-backed summary, not a new binary help capture. Historical help below or in references retains its original version and normalization.

`repo list --paginate` (also `repo ls --paginate`) fetches all pages starting at `--page`, retaining the selected ownership, group or user filters. Without it, only one page is fetched. `--all` removes the ownership filter; it does not enable pagination. For example, `glab repo list --group my-group --paginate --output json` returns the collected pages as one JSON result. The paginated text header reports the number collected instead of a single-page header.

`repo clone configured.example.com/group/project` recognizes the default host or another host in glab configuration. A dotted but unconfigured prefix remains part of the namespace because GitLab group names can contain dots; use a full URL for an unconfigured host. A configured hostname wins over a same-named group: include both host and group or use a full URL. This changes parsing, not clone authorization or credential requirements. Existing leaf-group destination/collision rules remain in force.

Archived projects are excluded from automatic push-target candidates, including fork lookup and head-repository selection. If all known local push remotes are archived, selection errors; review an active target before any separately approved push. This does not filter ordinary project listings unless requested, unarchive a repository, or authorize a push/fork.

Source: [list.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/project/list/list.go), [repo_clone.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/project/clone/repo_clone.go), [repo.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/glrepo/repo.go), [resolver.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/glrepo/resolver.go), [fork.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/project/fork/fork.go).


> **Historical help capture `519ea19f7`.** Official glab v1.128.0 macOS arm64 binary; source commit `519ea19f7d3e9c701a4063f277ae27254bbafdad`; binary archive SHA-256 `541cdde6a0f706b4b69fed9fb558b421a361f63408d072d78ffdf304aee04248`. Only fences with this adjacent key use this provenance. Each complete stdout capture preserves leading spaces, blank lines, Fang uppercase headings, spelling (including `Gitlab`), examples, wrapping, and truncation; only trailing spaces/tabs are removed. Other captures retain their prior provenance and bytes. Current markers override historical unmarked labels.

> Capture key `685c1cbd7`: checksum-verified macOS arm64 binary, source commit `685c1cbd74c882e0c93d7011657adde811582ed7`; archive SHA-256 `e77f5756c3c8d9ffeaef0bf234533f395680ab9f128a75cec4c1bd7a1049788c`. Only fences marked `685c1cbd7` use this capture. Normalization removes trailing spaces/tabs only; indentation, blank lines, wrapping, truncation, and product spelling (including `Gitlab`) are preserved. Other fences retain their individual prior provenance.

> Older capture notes below apply only to fences without a `help-capture` marker.


<!-- help-capture: 519ea19f7:c747e7e272c4 -->

```text

  Create, clone, fork, view, and manage GitLab projects. List and
  search for projects, and configure project settings such as
  mirroring and members.


  USAGE

    glab repo <command> [command] [--flags]

  COMMANDS

    archive [<repo>] [<dir>] [--flags]                                 Get an archive of the repository.
    clone [<repo> | -g <group>] [<dir>]  [-- <gitflags>...] [--flags]  Clone a GitLab repository or project.
    contributors [--flags]                                             Get repository contributors list.
    create [path] [--flags]                                            Create a new GitLab project/repository.
    delete [[<NAMESPACE>/]<NAME>] [--flags]                            Delete an existing project on GitLab.
    fork [<repo>] [--flags]                                            Fork a GitLab repository.
    list [--flags]                                                     Get list of repositories.
    members <command> [command] [--flags]                              Manage project members.
    mirror [<id | url | path>] [--flags]                               Configure mirroring on an existing project to sync with a remote repository.
    prune [--flags]                                                    Delete local Git branches whose merge request has been merged.
    publish <command> [command] [--flags]                              Publishes resources in the project.
    remote <subcommand> [command]                                      Manage Git remotes for a GitLab project.
    search [--flags]                                                   Search for GitLab repositories and projects by name.
    transfer [repo] [--flags]                                          Transfer a repository to a new namespace.
    update [path] [--flags]                                            Update an existing GitLab project or repository.
    view [repository] [--flags]                                        View a project or repository.

  FLAGS

    -h --help                                                          Show help for this command.

```

## repo archive

```

  Without a repository argument, archives the current repository.
  The repository accepts these shorthand references:
                                                                                                                        
  - repo                                                                                                                
  - namespace/repo                                                                                                      
  - namespace/group/repo                                                                                                
                                                                                                                        
  The second argument sets the directory to download the archive into.

  USAGE

    glab repo archive [<repo>] [<dir>] [--flags]

  EXAMPLES  
            
    $ glab repo archive profclems/glab                        
                                                              
    # Downloads zip file of current repository                
    $ glab repo archive                                       
                                                              
    # Downloads repo zip file into mydirectory                
    $ glab repo archive profclems/glab mydirectory            
                                                              
    # Finds repo for current user and download in ZIP format  
    $ glab repo archive profclems/glab --format=zip           
         
  FLAGS  
         
    -f --format  Optional. Specify format if you want a downloaded archive: tar.gz, tar.bz2, tbz, tbz2, tb2, bz2, tar, zip. (zip)
    -h --help    Show help for this command.
    -s --sha     The commit SHA to download. A tag, branch reference, or SHA can be used. Defaults to the tip of the default branch if not specified.
```

## repo clone

<!-- help-capture: 685c1cbd7:3155208a7ada -->

```text

  Clone a GitLab repository to your local machine. Specify the
  repository by name, namespace/repo path, full URL, or project ID.

  The command uses your configured protocol (SSH or HTTPS).

  To pass Git clone flags, add them after `--`. For example:
  `glab repo clone <repo> -- --branch <branch-name>`

  When you clone a fork you own, the command adds an `upstream`
  remote that points to the parent project.

  Use `--wiki` to clone the wiki repository associated with a project.


  USAGE

    glab repo clone [<repo> | -g <group>] [<dir>]  [-- <gitflags>...] [--flags]

  EXAMPLES

    # Clones repository into current directory
    glab repo clone gitlab-org/cli
    glab repo clone https://gitlab.com/gitlab-org/cli

    # Clones repository into 'mydirectory'
    glab repo clone gitlab-org/cli mydirectory

    # Clones a project's wiki repository
    glab repo clone --wiki gitlab-org/cli

    # Clones repository 'glab' for current user
    glab repo clone glab

    # Finds the project by the ID provided and clones it
    glab repo clone 4356677

    # Clones a specific branch
    glab repo clone gitlab-org/cli -- --branch development

    # Clones with a shallow clone (depth 1)
    glab repo clone gitlab-org/cli -- --depth 1

    # Clones with multiple Git flags
    glab repo clone gitlab-org/cli -- --branch main --single-branch --depth 1

    # Clones all repos in a group
    glab repo clone -g everyonecancontribute --paginate

    # Clones all repos in a group, except those in one subgroup
    glab repo clone -g mygroup --exclude-subgroup domain/backend --paginate

    # Clones all non-archived repos in a group
    glab repo clone -g everyonecancontribute --archived=false --paginate

    # Clones only active projects in a group
    glab repo clone -g everyonecancontribute --active=true --paginate

    # Clones from a GitLab Self-Managed or GitLab Dedicated instance
    GITLAB_HOST=salsa.debian.org glab repo clone myrepo

  FLAGS

    -g --group                Specify the group to clone repositories from.
    -p --preserve-namespace   Clone the repository in a subdirectory based on namespace.
    --active                  Limit by project status. When true, returns active projects. When false, returns projects that are archived or marked for deletion. Used with the --group flag.
    -a --archived             Limit by archived status. Use with '-a=false' to exclude archived repositories. Used with the --group flag.
    -G --include-subgroups    Include projects in subgroups of this group. Default is true. Used with the --group flag. (true)
    --exclude-subgroup        Skip projects in this subgroup, as a path relative to the group, not a numeric ID. Repeat the flag, or separate values with commas, to skip more than one. Projects shared from other namespaces are not affected. Used with the --group flag.
    -m --mine                 Limit by projects in the group owned by the current authenticated user. Used with the --group flag.
    -v --visibility           Limit by visibility: public, internal, private. Used with the --group flag.
    -I --with-issues-enabled  Limit by projects with the issues feature enabled. Default is false. Used with the --group flag.
    -M --with-mr-enabled      Limit by projects with the merge request feature enabled. Default is false. Used with the --group flag.
    -S --with-shared          Include projects shared to this group. Default is true. Used with the --group flag. (true)
    --paginate                Make additional HTTP requests to fetch all pages of projects before cloning. Respects --per-page.
    --page                    Page number. (1)
    --per-page                Number of items to list per page. (30)
    --wiki                    Clone the project's wiki repository.
    -h --help                 Show help for this command.

```

## repo alias: project

`glab project` is an alias of `glab repo`. Its parent help was independently checked against the same checksum-verified glab v1.123.0 binary and is identical to the [parent `glab repo` help above](#glab-repo-help), including the canonical `glab repo` usage line.

## repo contributors

<!-- help-capture: 519ea19f7:4e58f5d78eff -->

```text

  Lists the users who have contributed commits to the repository, with
  each contributor's commit count. Use `--repo` to target a different
  repository.


  USAGE

    glab repo contributors [--flags]

  EXAMPLES

    # List contributors for the current repository
    glab repo contributors

    # List contributors for a specific repository
    glab repo contributors -R gitlab-com/www-gitlab-com

  FLAGS

    -h --help      Show help for this command.
    --jq           Filter JSON output with a jq expression.
    -o --order     Return contributors ordered by name, email, or commits (orders by commit date) fields. (commits)
    -F --output    Format output as: text, json. (text)
    -p --page      Page number. (1)
    -P --per-page  Number of items to list per page. (30)
    -R --repo      Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    -s --sort      Sort direction for --order field: asc or desc.

```

## repo create

> Complete help captured from the checksum-verified glab v1.123.0 macOS arm64 release binary; see the v1.13.32 entry in `VERSION` for archive checksums. Only trailing whitespace is removed; indentation, blank lines, wrapping, truncation, and product spelling are preserved.

```text

  Creates the new project with your first configured host in your `glab`
  configuration. The host defaults to `GitLab.com` if not set. To set a host,
  provide either:

  - A `GITLAB_HOST` environment variable.
  - A full URL for the project.

  If you don't pass `--private`, `--internal`, or `--public`, the project uses the default project visibility of your
  GitLab instance.


  USAGE

    glab repo create [path] [--flags]

  EXAMPLES

    # Create a repository under your account using the current directory name.
    glab repo create

    # Create a repository under a group using the current directory name.
    glab repo create --group glab-cli

    # Create a repository with a specific name.
    glab repo create my-project

    # Create a repository for a group.
    glab repo create glab-cli/my-project

    # Create on a host other than gitlab.com.
    GITLAB_HOST=example.com glab repo create
    glab repo create <host>/path/to/repository

  FLAGS

    --defaultBranch   Branch name for the new project, overriding both the GitLab instance default and your local git configuration.
    -d --description  Description of the new project. Set to "-" to open an editor.
    -g --group        Namespace or group for the new project. Defaults to the current user's namespace.
    -h --help         Show help for this command.
    --internal        Make project internal: visible to any authenticated user.
    -n --name         Name of the new project.
    -p --private      Make project private: visible only to project members.
    -P --public       Make project public: visible without any authentication.
    --readme          Initialize project with `README.md`. The repository is cloned locally after creation to ensure the local branch matches the remote.
    --remoteName      Remote name for the Git repository you're in. Defaults to `origin` if not provided. (origin)
    -s --skipGitInit  Skip local repository setup (skips both 'git init' and cloning).
    -t --tag          The list of tags for the project.

```

## repo delete

```

  Delete an existing project on GitLab.                                                                                 
                                                                                                                        
  Without an argument, targets the project for the current repository.

  This permanently deletes the entire project, including:                                                               
                                                                                                                        
  - The Git repository.                                                                                                 
  - Issues and merge requests.                                                                                          
  - Wiki pages.                                                                                                         
  - CI/CD pipelines and job artifacts.                                                                                  
  - Other project content and settings.                                                                                 
                                                                                                                        
  This action cannot be undone.                                                                                         
                                                                                                                        
         
  USAGE  
         
    glab repo delete [[<NAMESPACE>/]<NAME>] [--flags]
            
  EXAMPLES  
            
    # Delete a personal project.                              
    $ glab repo delete dotfiles                               
                                                              
    # Delete a project in a GitLab group, or another project  
    # you have write access to:                               
    $ glab repo delete mygroup/dotfiles                       
    $ glab repo delete myorg/mynamespace/dotfiles             
         
  FLAGS  
         
    -h --help  Show help for this command.
    -y --yes   Skip the confirmation prompt and immediately delete the project.
```

## repo fork

<!-- help-capture: 685c1cbd7:cea5db708ce4 -->

```text

  Defaults to the current repository if no repository is specified.
  Use `--clone` and `--remote` to skip the interactive prompts.


  USAGE

    glab repo fork [<repo>] [--flags]

  EXAMPLES

    glab repo fork
    glab repo fork namespace/repo
    glab repo fork namespace/repo --clone

  FLAGS

    -c --clone  Clone the fork. Options: true, false.
    -h --help   Show help for this command.
    -n --name   The name assigned to the new project after forking.
    -p --path   The path assigned to the new project after forking.
    --remote    Add a remote for the fork. Options: true, false.

```

## repo list

```

  Get list of repositories.                                                                                             
         
  USAGE  
         
    glab repo list [--flags]  
            
  EXAMPLES  
            
    $ glab repo list          
         
  FLAGS  
         
    -a --all                List all projects on the instance.
    --archived              Limit by archived status. Use 'false' to exclude archived repositories. Used with the '--group' flag.
    -g --group              Return repositories in only the given group.
    -h --help               Show help for this command.
    -G --include-subgroups  Include projects in subgroups of this group. Default is false. Used with the '--group' flag.
    --member                List only projects of which you are a member.
    -m --mine               List only projects you own. Default if no filters are provided.
    -o --order              Return repositories ordered by id, name, path, created_at, updated_at, similarity, star_count, last_activity_at. (last_activity_at)
    -F --output             Format output as: text, json. (text)
    -p --page               Page number. (1)
    -P --per-page           Number of items to list per page. (30)
    -s --sort               Sort direction for --order field: asc or desc.
    --starred               List only starred projects.
    -u --user               List user projects.
```

## repo members

```

  Add or remove members from a GitLab project.                                                                          
                                                                                                                        
         
  USAGE  
         
    glab repo members <command> [command] [--flags]  
            
  COMMANDS  
            
    add [--flags]     Add a member to the project.
    remove [--flags]  Remove a member from the project.
         
  FLAGS  
         
    -h --help         Show help for this command.
```

## repo mirror

```

  Configure repository mirroring for an existing GitLab project.                                                        
                                                                                                                        
  The GitLab project must already exist. This command configures mirroring                                              
  on existing projects but does not create new projects.                                                                
                                                                                                                        
  Mirror types:                                                                                                         
                                                                                                                        
  - Pull mirror: Syncs changes from an external repository to your GitLab project. The external repository is the source
  of truth. Use pull mirrors to sync from GitHub, Bitbucket, or other GitLab instances.                                 
  - Push mirror: Syncs changes from your GitLab project to an external repository. Your GitLab project is the source of 
  truth. Use push mirrors to sync to GitHub, Bitbucket, or other GitLab instances.                                      
                                                                                                                        
  Authentication:                                                                                                       
                                                                                                                        
  - For pull mirrors from private repositories, embed credentials in the URL:                                           
  `https://username:token@gitlab.example.com/org/repo`                                                                  
  - For push mirrors to private repositories, configure credentials in the GitLab UI or use SSH URLs with deploy keys.  
                                                                                                                        
         
  USAGE  
         
    glab repo mirror [ID | URL | PATH] [--flags]                                                                      
            
  EXAMPLES  
            
    # Create a project, then configure pull mirroring                                                                 
    $ glab repo create mygroup/myproject --public                                                                     
    $ glab repo mirror mygroup/myproject --direction=pull --url="https://gitlab.example.com/org/repo"                 
                                                                                                                      
    # Configure pull mirroring from a private repository                                                              
    $ glab repo mirror mygroup/myproject --direction=pull --url="https://username:token@gitlab.example.com/org/priv…  
                                                                                                                      
    # Configure pull mirroring for protected branches only                                                            
    $ glab repo mirror mygroup/myproject --direction=pull --url="https://gitlab.example.com/org/repo" --protected-b…  
                                                                                                                      
    # Configure push mirroring to another GitLab instance                                                             
    $ glab repo mirror mygroup/myproject --direction=push --url="https://gitlab-backup.example.com/backup/myproject"  
                                                                                                                      
    # Configure push mirroring and allow divergent refs                                                               
    $ glab repo mirror mygroup/myproject --direction=push --url="https://gitlab-backup.example.com/backup/repo" --a…  
         
  FLAGS  
         
    --allow-divergence         Determines if divergent refs are skipped.
    --direction                Mirror direction. Options: pull, push. (pull)
    --enabled                  Determines if the mirror is enabled. (true)
    -h --help                  Show help for this command.
    --protected-branches-only  Determines if only protected branches are mirrored.
    --url                      The target URL to which the repository is mirrored.
```

## repo publish

```

  Publishes resources in the project.                                                                                   
                                                                                                                        
  Currently only supports publishing CI/CD components to the catalog.                                                   
                                                                                                                        
         
  USAGE  
         
    glab repo publish <command> [command] [--flags]  
            
  COMMANDS  
            
    catalog <tag-name>  [Experimental] Publishes CI/CD components to the catalog.
         
  FLAGS  
         
    -h --help           Show help for this command.
```

## repo remote

```

  Manage Git remotes for GitLab projects using project references instead of full URLs.

  USAGE

    glab repo remote <subcommand> [--flags]

  COMMANDS

    add <namespace/project>  Add a Git remote for a GitLab project.

  FLAGS

    -h --help  Show help for this command.
```

## repo remote add

```

  Add a Git remote for a GitLab project using a project reference.

  The remote name defaults to the first path component (the namespace), so the remote identifies where the repository lives.

  USAGE

    glab repo remote add <namespace/project> [--flags]

  EXAMPLES

    # Add a remote repository (remote named "alice")
    $ glab repo remote add alice/my-project

    # Add a remote repository with a custom name
    $ glab repo remote add alice/my-project --name upstream

    # Add a remote repository in a subgroup (remote named "group")
    $ glab repo remote add group/subgroup/my-project

  FLAGS

    -h --help      Show help for this command.
    -n --name      Name for the remote (default: first path component)
    -p --protocol  Git protocol: ssh, https (default: git_protocol config)
```

## repo search

```

  Search for GitLab repositories and projects by name.                                                                  
         
  USAGE  
         
    glab repo search [--flags]        
            
  EXAMPLES  
            
    $ glab project search -s "title"  
    $ glab repo search -s "title"     
    $ glab project find -s "title"    
    $ glab project lookup -s "title"  
         
  FLAGS  
         
    -h --help      Show help for this command.
    -F --output    Format output as: text, json. (text)
    -p --page      Page number. (1)
    -P --per-page  Number of items to list per page. (20)
    -s --search    A string contained in the project name.
```

## repo transfer

```

  Transfer a repository to a new namespace.                                                                             
         
  USAGE  
         
    glab repo transfer [repo] [--flags]                                  
            
  EXAMPLES  
            
    $ glab repo transfer profclems/glab --target-namespace notprofclems  
         
  FLAGS  
         
    -h --help              Show help for this command.
    -t --target-namespace  The namespace where your project should be transferred to.
    -y --yes               Warning: Skip confirmation prompt and force transfer operation. Transfer cannot be undone.
```

## repo update

```

  Update an existing GitLab project or repository.                                                                      
         
  USAGE  
         
    glab repo update [path] [--flags]                                    
            
  EXAMPLES  
            
    # Update the description for my-project.                             
    $ glab repo update my-project --description "This project is cool."  
                                                                         
    # Update the default branch for my-project.                          
    $ glab repo update my-project --defaultBranch main                   
                                                                         
    # Archive my-project.                                                
    $ glab repo update my-project --archive                              
    $ glab repo update my-project --archive=true                         
                                                                         
    # Unarchive my-project.                                              
    $ glab repo update my-project --archive=false                        
         
  FLAGS  
         
    --archive         Whether the project should be archived.
    --defaultBranch   New default branch for the project.
    -d --description  New description for the project.
    -h --help         Show help for this command.
```

## repo view

<!-- help-capture: 685c1cbd7:835e4ed27152 -->

```text

  Display the description and README of a project, or open it in the browser.


  USAGE

    glab repo view [repository] [--flags]

  EXAMPLES

    # View project information for the current directory.
    # Must be a Git repository.
    glab repo view

    # View project information of specified name.
    # glab repo view my-project
    glab repo view user/repo
    glab repo view group/namespace/repo

    # Specify repository by full [Git] URL.
    glab repo view git@gitlab.com:user/repo.git
    glab repo view https://gitlab.company.org/user/repo
    glab repo view https://gitlab.company.org/user/repo.git

  FLAGS

    -b --branch  View a specific branch of the repository.
    -h --help    Show help for this command.
    --jq         Filter JSON output with a jq expression.
    -F --output  Format output as: text, json. (text)
    -w --web     Open a project in the browser.

```

