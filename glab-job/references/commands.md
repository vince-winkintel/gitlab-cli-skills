# glab job help

Retained binary help fences are historical, unchanged, and retain their original provenance. New v1.140.0 behavior below is source-backed authored guidance, not a new capture.

## Artifact reference troubleshooting (glab v1.140.0 documentation)

Artifact reference guidance now also lists `refs/merge-requests/<iid>/train` for merge-train pipelines, alongside `/head` and `/merge`. This documents the existing reference interface; it does not establish a new server feature minimum. A 404 by reference can require checking pipeline/ref and artifact availability; use the linked [GitLab troubleshooting](https://docs.gitlab.com/api/job_artifacts/#error-404-not-found-when-you-download-artifacts-by-reference) rather than assuming the token needs broader access.


Source (glab v1.140.0): [artifact.go](https://gitlab.com/gitlab-org/cli/-/blob/4f7fcdcd05f877a586ed541e6e19a3395c7d5c1c/internal/commands/job/artifact/artifact.go).


> Help output captured from `glab job --help`.

```

  Work with GitLab CI/CD jobs.                                                                                          
         
  USAGE  
         
    glab job <command> [command] [--flags]  
            
  COMMANDS  
            
    artifact <refName> <jobName> [--flags]  Download all artifacts from the last pipeline.
         
  FLAGS  
         
    -h --help                               Show help for this command.
    -R --repo                               Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

## job artifact

```

  Download all artifacts from the last pipeline.                                                                        
         
  USAGE  
         
    glab job artifact <refName> <jobName> [--flags]      
            
  EXAMPLES  
            
    $ glab job artifact main build                       
    $ glab job artifact main deploy --path="artifacts/"  
    $ glab job artifact main deploy --list-paths         
         
  FLAGS  
         
    -h --help        Show help for this command.
    -l --list-paths  Print the paths of downloaded artifacts.
    -p --path        Path to download the artifact files. (./)
    -R --repo        Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

