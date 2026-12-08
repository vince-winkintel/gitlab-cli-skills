# glab ci help

## Manual status policy and URL selection

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

`ci status --wait --fail-on-manual blocking` exits 1 when a stopped pipeline has blocking manual jobs (`allow_failure: false`); `all` also fails for optional manual jobs. Without the flag, existing status exit behavior is retained. This is a string choice, not a boolean. The check runs for successful/manual stopped pipelines and lists unrun manual jobs on stderr. Bridge jobs are not listed; an otherwise unexplained blocking manual action still fails. JSON output rejects `--fail-on-manual`, as well as live/wait/compact modes.

`ci status --wait --pipeline-id 12345 -R group/project` or `ci status --wait https://gitlab.example.com/group/project/-/pipelines/12345` pins one pipeline, even if another starts on the branch. `--branch` and `--pipeline-id` are mutually exclusive; a pipeline URL rejects both selectors. URL selection chooses its project and host, so verify the URL/actor before fetching private data. A URL does not authorize trusting an arbitrary host with environment credentials. Missing-pipeline errors identify the selected pipeline/project and print once.

`ci trace https://gitlab.example.com/group/project/-/jobs/12345` selects that job's host/project; it rejects branch/pipeline filters. Numeric IDs select a job directly; branch/pipeline filters apply to interactive/name lookup. Logs can contain secrets; retain the existing disclosure boundaries. Pipeline stage display follows configured stage order, with creation time/ID ordering within stages and fallback when stage configuration cannot be obtained; do not interpret display order as an API schema guarantee.

Source: [status.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/ci/status/status.go), [manual_jobs.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/ci/ciutils/manual_jobs.go), [trace.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/ci/trace/trace.go), [view.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/ci/view/view.go), [pipeline.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/api/pipeline.go), [url_parser.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/cmdutils/url_parser.go).


## Relative list dates and job-script inspection

Requires glab v1.134.0 or later. This is a source-backed summary, not a new binary help capture. Historical help below or in references retains its original version and normalization.

The `ci list` flags `--updated-after` and `--updated-before` support these forms.

Date filters accept `YYYY-MM-DD`, RFC 3339 timestamps, or signed offsets with `d`, `w`, `m`, or `y` (for example `-7d`, `2w`, `-1m`, `1y`). Positive offsets are in the future; `0d` is today. Dates and offsets resolve to local midnight, so a before-date excludes that day. Month/year arithmetic clamps to the last day of the target month. Use an explicit RFC 3339 timestamp for reproducible CI/scripts, or `TZ=UTC` on Linux/macOS. Both `--updated-after=-7d` and a separate `-7d` argument are accepted by `ci list`; this does not apply to every glab date flag.

For CI use `glab ci list --updated-after=-7d`; explicitly empty CI date values retain their existing no-filter meaning. `ci status --live` polls the selected pipeline by ID rather than rediscovering it on each pass, and keeps polling `canceling` until it becomes `canceled` before applying the existing superseded-pipeline handling.

`ci config compile --job test-job` asks GitLab to resolve the configuration and prints that job's `before_script`, `script`, then a `# after_script` section. An explicitly empty `--job` is rejected. It errors for an unknown job (listing available names) or a job with no script, such as a trigger-only job. Compilation is a remote lint/config-resolution request; approve sending local configuration and resolving includes. Treat returned shell text as untrusted data: do not pipe it into a shell or treat it as a complete Runner environment. In particular, printing `after_script` after the main script does not reproduce its separate execution context.

Source: [list.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/ci/list/list.go), [date_flag.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/cmdutils/date_flag.go), [relative_date.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/utils/relative_date.go), [compile.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/ci/config/compile/compile.go), [status.go](https://gitlab.com/gitlab-org/cli/-/blob/589b73a5b7ab21689e28cf26176bd5a4b589df16/internal/commands/ci/status/status.go).


> Capture key `685c1cbd7`: checksum-verified macOS arm64 binary, source commit `685c1cbd74c882e0c93d7011657adde811582ed7`; archive SHA-256 `e77f5756c3c8d9ffeaef0bf234533f395680ab9f128a75cec4c1bd7a1049788c`. Only fences marked `685c1cbd7` use this capture. Normalization removes trailing spaces/tabs only; indentation, blank lines, wrapping, truncation, and product spelling (including `Gitlab`) are preserved. Other fences retain their individual prior provenance.

> Older capture notes below apply only to fences without the `685c1cbd7` marker.

> Capture key `d43ccacec`: checksum-verified macOS arm64 release binary, source commit `d43ccacecb043b0c060dd13224cf993140db6c2b`, binary archive SHA-256 `04aad4d989d98cb030318e09359f02e0ba2637ede682ec0dee1f5974dedd44c1`. Marked help preserves all renderer output except trailing spaces/tabs; unmarked blocks retain their stated older provenance.

> The unchanged `ci view` block follows capture key `d43ccacec` above. Other unmarked child blocks retain their prior captures.

<!-- help-capture: 685c1cbd7:cce45d5477c0 -->

```text

  Manages CI/CD pipelines and jobs in your GitLab project.

  Use these commands to manage CI/CD pipelines and jobs. You can also
  lint and compile CI/CD configuration files.

  The `pipe` and `pipeline` aliases are deprecated. Use `ci` instead.


  USAGE

    glab ci <command> [command] [--flags]

  COMMANDS

    artifact <refName> <jobName> [--flags]   Download all artifacts from the last pipeline.
    cancel <command> [command]               Cancel a running pipeline or job.
    config <command> [command] [--flags]     View and inspect GitLab CI/CD configuration.
    delete <id> [--flags]                    Delete CI/CD pipelines.
    get [--flags]                            Get the details of a CI/CD pipeline.
    lint [--flags]                           Check if your `.gitlab-ci.yml` file is valid.
    list [--flags]                           List CI/CD pipelines.
    retry [<job-id | job-name>] [--flags]    Retry a CI/CD job.
    run [--flags]                            Create a new CI/CD pipeline.
    run-trig [--flags]                       Run a CI/CD pipeline trigger.
    status [--flags]                         View CI/CD pipeline status.
    trace [<job-id>|<job-name>] [--flags]    Trace a CI/CD job log in real time.
    trigger [<job-id | job-name>] [--flags]  Trigger a manual CI/CD job.
    view [<branch | tag>] [--flags]          View, run, retry, and cancel CI/CD pipeline jobs.

  FLAGS

    -h --help                                Show help for this command.
    -R --repo                                Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.

```

## ci artifact

```
Command "artifact" is deprecated, use 'glab job artifact' instead.

  Download all artifacts from the last pipeline.                                                                        
         
  USAGE  
         
    glab ci artifact <refName> <jobName> [--flags]               
            
  EXAMPLES  
            
    # Download all artifacts from the main branch and build job  
    $ glab ci artifact main build                                
    $ glab ci artifact main deploy --path="artifacts/"           
         
  FLAGS  
         
    -h --help  Show help for this command.
    -p --path  Path to download the artifact files. (./)
    -R --repo  Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

## ci cancel

```

  Cancel a running pipeline or job.                                                                                     
         
  USAGE  
         
    glab ci cancel <command> [command] [--flags]  
            
  COMMANDS  
            
    job <id> [--flags]       Cancel CI/CD jobs.
    pipeline <id> [--flags]  Cancel CI/CD pipelines.
         
  FLAGS  
         
    -h --help                Show help for this command.
    -R --repo                Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

## ci config

```

  Work with GitLab CI/CD configuration.                                                                                 
         
  USAGE  
         
    glab ci config <command> [command] [--flags]  
            
  COMMANDS  
            
    compile    View the fully expanded CI/CD configuration.
         
  FLAGS  
         
    -h --help  Show help for this command.
    -R --repo  Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

## ci delete

```

  Delete CI/CD pipelines.                                                                                               
         
  USAGE  
         
    glab ci delete <id> [--flags]                      
            
  EXAMPLES  
            
    $ glab ci delete 34                                
    $ glab ci delete 12,34,2                           
    $ glab ci delete --source=api                      
    $ glab ci delete --status=failed                   
    $ glab ci delete --older-than 24h                  
    $ glab ci delete --older-than 24h --status=failed  
         
  FLAGS  
         
    --dry-run     Simulate process, but do not delete anything.
    -h --help     Show help for this command.
    --older-than  Filter pipelines older than the given duration. Valid units: h, m, s, ms, us, ns. (0s)
    --page        Page number.
    --paginate    Make additional HTTP requests to fetch all pages of projects before cloning. Respects '--per-page'.
    --per-page    Number of items to list per page.
    -R --repo     Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
    --source      Filter pipelines by source: api, chat, external, external_pull_request_event, merge_request_event, ondemand_dast_scan, ondemand_dast_validation, parent_pipeline, pipeline, push, schedule, security_orchestration_policy, trigger, web, webide.
    -s --status   Delete pipelines by status: running, pending, success, failed, canceled, skipped, created, manual.
```

## ci get

```

  Get JSON of a running CI/CD pipeline on the current or other specified branch.                                        
         
  USAGE  
         
    glab ci get [--flags]               
            
  EXAMPLES  
            
    $ glab ci get                       
    $ glab ci -R some/project -p 12345  
         
  FLAGS  
         
    -b --branch            Check pipeline status for a branch. (default current branch)
    -h --help              Show help for this command.
    -F --output            Format output. Options: text, json. (text)
    -p --pipeline-id       Provide pipeline ID.
    -R --repo              Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
    -d --with-job-details  Show extended job information.
    --with-variables       Show variables in pipeline. Requires the Maintainer role.
```

## ci lint

```

  Checks if your `.gitlab-ci.yml` file is valid.                                                                        
         
  USAGE  
         
    glab ci lint [--flags]                          
            
  EXAMPLES  
            
    # Uses .gitlab-ci.yml in the current directory  
    $ glab ci lint                                  
    $ glab ci lint .gitlab-ci.yml                   
    $ glab ci lint path/to/.gitlab-ci.yml           
         
  FLAGS  
         
    --dry-run       Run pipeline creation simulation.
    -h --help       Show help for this command.
    --include-jobs  Response includes the list of jobs that would exist in a static check or pipeline simulation.
    --ref           When 'dry-run' is true, sets the branch or tag context for validating the CI/CD YAML configuration.
    -R --repo       Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

## ci list

<!-- help-capture: 685c1cbd7:b7950216ff01 -->

```text

  Defaults to the current project. Use `--status` to filter pipelines by status.


  USAGE

    glab ci list [--flags]

  EXAMPLES

    glab ci list
    glab ci list --status=failed

  FLAGS

    -h --help            Show help for this command.
    --jq                 Filter JSON output with a jq expression.
    -n --name            Return only pipelines with the given name.
    -o --order           Order pipelines by this field. Options: id, status, ref, updated_at, user_id. (id)
    -F --output          Format output. Options: text, json. (text)
    -p --page            Page number. (1)
    -P --per-page        Number of items to list per page. Defaults to the GitLab API default (20).
    -r --ref             Return only pipelines for the given ref.
    -R --repo            Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    --scope              Return only pipelines with the given scope. Options: running, pending, finished, branches, tags.
    --sha                Return only pipelines with the given SHA.
    --sort               Sort direction for '--order': asc or desc. (desc)
    --source             Return only pipelines triggered by the given source. For the full list, see https://docs.gitlab.com/ci/jobs/job_rules/#ci_pipeline_source-predefined-variable. Commonly used options: merge_request_event, parent_pipeline, pipeline, push, trigger.
    -s --status          Filter pipelines by status. Options: running, pending, success, failed, canceled, skipped, created, manual, waiting_for_resource, preparing, scheduled.
    -a --updated-after   Return only pipelines updated after the specified date. Expected in ISO 8601 format (2019-03-15T08:00:00Z).
    -b --updated-before  Return only pipelines updated before the specified date. Expected in ISO 8601 format (2019-03-15T08:00:00Z).
    -u --username        Return only pipelines triggered by the given username.
    -y --yaml-errors     Return only pipelines with invalid configurations.

```

## ci retry

```

  Retry a CI/CD job.                                                                                                    
         
  USAGE  
         
    glab ci retry <job-id> [--flags]       
            
  EXAMPLES  
            
    # Interactively select a job to retry  
    $ glab ci retry                        
                                           
    # Retry job with ID 224356863          
    $ glab ci retry 224356863              
                                           
    # Retry job with the name 'lint'       
    $ glab ci retry lint                   
         
  FLAGS  
         
    -b --branch       The branch to search for the job. (default current branch)
    -h --help         Show help for this command.
    -p --pipeline-id  The pipeline ID to search for the job.
    -R --repo         Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

## ci run

```

  The `--branch` option is available for all pipeline types.                                                            
                                                                                                                        
  The options for variables are incompatible with merge request pipelines.                                              
  If used with merge request pipelines, the command fails with a message like `ERROR: if any flags in the group [output 
  output-format] are set none of the others can be`                                                                     
                                                                                                                        
  Specify one or more pipeline inputs using the `-i` or `--input` flag for each                                         
  input. Each input flag uses the format `key:value`.                                                                   
                                                                                                                        
  The values are typed and will default to `string` unless a type is explicitly                                         
  specified. To specify a type, use the `type(value)` syntax. For example,                                              
  `key:string(value)` will pass the string `value` as the input.                                                        
                                                                                                                        
  Valid types are:                                                                                                      
                                                                                                                        
  - `string`: A string value. This is the default type. For example, `key:string(value)`.                               
  - `int`: An integer value. For example, `key:int(42)`.                                                                
  - `float`: A floating-point value. For example, `key:float(3.14)`.                                                    
  - `bool`: A boolean value. For example, `key:bool(true)`.                                                             
  - `array`: An array of strings. For example, `key:array(foo,bar)`.                                                    
                                                                                                                        
  An array of strings can be specified with a trailing comma. For example,                                              
  `key:array(foo,bar,)` will pass the array `[foo, bar]`. `array()` specifies an                                        
  empty array. To pass an array with the empty string, use `array(,)`.                                                  
                                                                                                                        
  Value arguments containing parentheses should be escaped from the shell with                                          
  quotes. For example, `--input key:array(foo,bar)` should be written as                                                
  `--input 'key:array(foo,bar)'`.                                                                                       
                                                                                                                        
         
  USAGE  
         
    glab ci run [--flags]                                                                                             
            
  EXAMPLES  
            
    $ glab ci run                                                                                                     
    $ glab ci run --variables \"key1:value,with,comma\"                                                               
    $ glab ci run -b main                                                                                             
    $ glab ci run --web                                                                                               
    $ glab ci run --mr                                                                                                
                                                                                                                      
    # Specify CI variables                                                                                            
    $ glab ci run -b main --variables-env key1:val1                                                                   
    $ glab ci run -b main --variables-env key1:val1,key2:val2                                                         
    $ glab ci run -b main --variables-env key1:val1 --variables-env key2:val2                                         
    $ glab ci run -b main --variables-file MYKEY:file1 --variables KEY2:some_value                                    
                                                                                                                      
    # Specify CI inputs                                                                                               
    $ glab ci run -b main --input key1:val1 --input key2:val2                                                         
    $ glab ci run -b main --input "replicas:int(3)" --input "debug:bool(false)" --input "regions:array(us-east,eu-w…  
                                                                                                                      
    // For an example of 'glab ci run -f' with a variables file, see                                                  
    // [Run a CI/CD pipeline with variables from a file](https://docs.gitlab.com/editor_extensions/gitlab_cli/#run-…  
    // in the GitLab documentation.                                                                                   
         
  FLAGS  
         
    -b --branch          Create pipeline on branch/ref <string>.
    -h --help            Show help for this command.
    -i --input           Pass inputs to pipeline in format '<key>:<value>'. Cannot be used for merge request pipelines. See documentation for examples.
    --mr                 Run merge request pipeline instead of branch pipeline.
    -R --repo            Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
    --variables          Pass variables to pipeline in format <key>:<value>. Cannot be used for MR pipelines.
    --variables-env      Pass variables to pipeline in format <key>:<value>. Cannot be used for MR pipelines.
    --variables-file     Pass file contents as a file variable to pipeline in format <key>:<filename>. Cannot be used for MR pipelines.
    -f --variables-from  Json file with variables for pipeline execution. Expects array of hashes, each with at least 'key' and 'value'. Cannot be used for MR pipelines.
    -w --web             Open pipeline in a browser. Uses default browser, or browser specified in BROWSER environment variable.
```

## ci run-trig

```

  Specify one or more pipeline inputs using the `-i` or `--input` flag for each                                         
  input. Each input flag uses the format `key:value`.                                                                   
                                                                                                                        
  The values are typed and will default to `string` unless a type is explicitly                                         
  specified. To specify a type, use the `type(value)` syntax. For example,                                              
  `key:string(value)` will pass the string `value` as the input.                                                        
                                                                                                                        
  Valid types are:                                                                                                      
                                                                                                                        
  - `string`: A string value. This is the default type. For example, `key:string(value)`.                               
  - `int`: An integer value. For example, `key:int(42)`.                                                                
  - `float`: A floating-point value. For example, `key:float(3.14)`.                                                    
  - `bool`: A boolean value. For example, `key:bool(true)`.                                                             
  - `array`: An array of strings. For example, `key:array(foo,bar)`.                                                    
                                                                                                                        
  An array of strings can be specified with a trailing comma. For example,                                              
  `key:array(foo,bar,)` will pass the array `[foo, bar]`. `array()` specifies an                                        
  empty array. To pass an array with the empty string, use `array(,)`.                                                  
                                                                                                                        
  Value arguments containing parentheses should be escaped from the shell with                                          
  quotes. For example, `--input key:array(foo,bar)` should be written as                                                
  `--input 'key:array(foo,bar)'`.                                                                                       
                                                                                                                        
         
  USAGE  
         
    glab ci run-trig [--flags]                                                                                        
            
  EXAMPLES  
            
    $ glab ci run-trig -t xxxx                                                                                        
    $ glab ci run-trig -t xxxx -b main                                                                                
                                                                                                                      
    # Specify CI variables                                                                                            
    $ glab ci run-trig -t xxxx -b main --variables key1:val1                                                          
    $ glab ci run-trig -t xxxx -b main --variables key1:val1,key2:val2                                                
    $ glab ci run-trig -t xxxx -b main --variables key1:val1 --variables key2:val2                                    
                                                                                                                      
    # Specify CI inputs                                                                                               
    $ glab ci run-trig -t xxxx -b main --input key1:val1 --input key2:val2                                            
    $ glab ci run-trig -t xxxx -b main --input "replicas:int(3)" --input "debug:bool(false)" --input "regions:array…  
         
  FLAGS  
         
    -b --branch  Create pipeline on branch or reference <string>.
    -h --help    Show help for this command.
    -i --input   Pass inputs to pipeline in format '<key>:<value>'. Cannot be used for merge request pipelines. See documentation for examples.
    -R --repo    Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
    -t --token   Pipeline trigger token. Can be omitted only if the `CI_JOB_TOKEN` environment variable is set.
    --variables  Pass variables to pipeline in the format <key>:<value>. Multiple variables can be comma-separated or specified by repeating the flag.
```

## ci status

```
View CI/CD pipeline status.

Defaults to the current branch.
Use --live for real-time updates. Use --compact for a condensed view.

USAGE
  glab ci status [flags]

EXAMPLES
  # View the pipeline status in real time
  glab ci status --live

  # Wait until the pipeline is finished, without an interactive action prompt
  glab ci status --wait

  # A more compact view
  glab ci status --compact

  # Get the pipeline for the main branch
  glab ci status --branch=main

  # Get the pipeline for the current branch
  glab ci status

FLAGS
  -b, --branch string  Check pipeline status for a branch. Defaults to the current branch.
  -c, --compact        Show status in compact format.
      --jq string      Filter JSON output with a jq expression.
  -l, --live           Show status in real time until the pipeline ends.
  -F, --output string  Format output as: text, json. JSON is not compatible with --live, --wait, or --compact. (default "text")
  -w, --wait           Wait to return until the pipeline is finished, and provide output without a prompt.

INHERITED FLAGS
  -h, --help           Show help for this command.
  -R, --repo string    Select another repository. OWNER/REPO, GROUP/NAMESPACE/REPO, full URL, and Git URL are accepted.
```

## ci trace

```

  Trace a CI/CD job log in real time.                                                                                   
         
  USAGE  
         
    glab ci trace [<job-id>] [--flags]     
            
  EXAMPLES  
            
    # Interactively select a job to trace  
    $ glab ci trace                        
                                           
    # Trace job with ID 224356863          
    $ glab ci trace 224356863              
                                           
    # Trace job with the name 'lint'       
    $ glab ci trace lint                   
         
  FLAGS  
         
    -b --branch       The branch to search for the job. (default current branch)
    -h --help         Show help for this command.
    -p --pipeline-id  The pipeline ID to search for the job.
    -R --repo         Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

## ci trigger

```

  Trigger a manual CI/CD job.                                                                                           
         
  USAGE  
         
    glab ci trigger <job-id> [--flags]       
            
  EXAMPLES  
            
    # Interactively select a job to trigger  
    $ glab ci trigger                        
                                             
    # Trigger manual job with id 224356863   
    $ glab ci trigger 224356863              
                                             
    # Trigger manual job with name lint      
    $ glab ci trigger lint                   
         
  FLAGS  
         
    -b --branch       The branch to search for the job. (default current branch)
    -h --help         Show help for this command.
    -p --pipeline-id  The pipeline ID to search for the job.
    -R --repo         Select another repository. Can use either `OWNER/REPO` or `GROUP/NAMESPACE/REPO` format. Also accepts full URL or Git URL.
```

## ci view

> Capture `d43ccacec` (key above).

```text

  Supports viewing, running, tracing, and canceling jobs.

  Use arrow keys to navigate jobs and logs.

  - `Enter` to toggle through a job's logs / traces, or display a child pipeline.
    Trigger jobs are marked with a `»`.
  - `Esc` or `q` to close the logs or trace, or return to the parent pipeline.
  - `Ctrl+R`, `Ctrl+P` to run, retry, or play a job. Use `Tab`, arrow keys, or
    `h`/`j`/`k`/`l` to navigate the modal, and `Enter` to confirm.
  - `Ctrl+D` to cancel a job. If the selected job isn't running or pending,
    quits the CI/CD view.
  - `Ctrl+S` to show the full name of the selected job.
  - `Ctrl+Q` to quit the CI/CD view.
  - `Ctrl+Space` to suspend application and view the logs. Similar to `glab ci trace`.
  - Supports `vi` style bindings and arrow keys for navigating jobs and logs.

  Job names too long for their box scroll while the job is selected.


  USAGE

    glab ci view [<branch | tag>] [--flags]

  EXAMPLES

    # Use the current branch
    glab ci view

    # View the latest pipeline on main
    glab ci view main

    # View the latest pipeline on main using a flag
    glab ci view -b main

    # View the latest pipeline on main for another project
    glab ci view -b main -R myusername/myproject

  FLAGS

    -b --branch      Check pipeline status for a branch or tag. Defaults to the current branch.
    -h --help        Show help for this command.
    -p --pipelineid  Check pipeline status for a specific pipeline ID.
    -R --repo        Select another repository. You can use either OWNER/REPO or GROUP/NAMESPACE/REPO. The full URL or Git URL is also accepted.
    -w --web         Open pipeline in a browser. Uses the default browser, or the browser specified in the BROWSER environment variable.

```

