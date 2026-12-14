# glab api command reference

The retained help fences below are historical; the v1.139.0 sections are authored source-backed summaries.

## Raw API JSON filtering (glab v1.139.0+)

`glab api user --jq '.username'` filters successful JSON responses with the built-in jq evaluator; strings print raw and other values as compact JSON, one per line. It requires `--output json` (the default), so `--output ndjson --jq ...` fails before the request. The expression is parsed before execution. Non-JSON, HTTP error and GraphQL-error responses remain unfiltered; empty bodies print nothing. Malformed/trailing JSON errors instead of silently filtering a prefix. Large integers retain precision, and `<`, `>` and `&` are not HTML-escaped.

`--paginate --jq '.[].title'` evaluates each page separately. For aggregate operations use `glab api issues --paginate --output ndjson | jq -s 'length'`. `--include` still prints HTTP headers; `--silent` suppresses the body. Filtering does not change method, mutation, authentication or pagination semantics. The raw API path calls its HTTP client directly; this change does not add the shared client-go retry policy or the Dependency Firewall's specialized 429 gate to `glab api`. Do not automatically replay a write after a filter/output failure.

Source: [api.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/commands/api/api.go), [jq_flag.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/cmdutils/jq_flag.go), [jq_filter.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/iostreams/jq_filter.go), [client.go](https://gitlab.com/gitlab-org/cli/-/blob/98e158fceb0268f14ba088c85194a0d1db9c856e/internal/api/client.go).


## Injected HTTP debug output

With glab v1.137.0+, the command factory reads `GLAB_DEBUG_HTTP` and injects its stderr writer into API clients. A nil writer disables HTTP dumps; low-level client construction no longer independently reads that variable or writes process-global stderr. This is an internal refactor, not a new public flag or expanded redaction guarantee. Normal CLI debugging still uses stderr and retains narrow redaction filters, not a guarantee that dumps are safe to share.

Injection is propagated through REST/GraphQL, repository resolution, GitLab.com clients, unauthenticated login checks, Artifact Registry ID-token exchange/get-token/login, verified apt key requests and Docker credential-helper/refresh clients. Their credential, TLS, same-host redirect and environment-token restrictions remain; keep HTTP debugging disabled for credential-producing flows. This does not unify retry semantics: `glab api` still uses raw HTTP without automatic failed-request retries, while shared client-go requests use their separate retry policy.

Source: [client.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/api/client.go), [factory.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/cmdutils/factory.go), [idtoken.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/api/artifactregistry/idtoken.go), [login.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/artifactregistry/login/login.go), [docker.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/auth/docker/docker.go), [artifact_registry.go](https://gitlab.com/gitlab-org/cli/-/blob/fe8788b4cf117b6ca6737bdd9dc09c4086f61985/internal/commands/auth/docker/artifact_registry.go).


## HTTP debug redaction limits

`GLAB_DEBUG_HTTP` redacts selected request headers, credential query parameters, and recognized fields in JSON/form request and response bodies. JSON fields are the exact names `token`, `access_token`, `refresh_token`, `id_token`, `runners_token`, `device_code`, `private_token`, and `job_token`; forms and query strings also cover `code`, `code_verifier`, and `client_secret`. This is a narrow field filter: unknown or differently cased keys, plain text, malformed/unparsed content, response headers, and other sensitive payloads may remain. The real API response and normal command stdout are unchanged and can still contain secrets. Keep debugging disabled during token issuance/rotation and protected handoffs; do not treat a debug dump as safe to paste or upload.

## Rate limits and lazy paging

Requires glab v1.136.0 or later. This is a source-backed summary, not captured binary help; historical help retains its original bytes and provenance.

The shared GitLab client-go client fails promptly on HTTP 429 with positive `Retry-After` and no `Ratelimit-Reset`, instead of repeatedly retrying within the whole rate-limit window. A 429 with `Ratelimit-Reset` retains that client's rate-limit retry path. This policy does not govern `glab api`: it uses the raw HTTP client and does not automatically retry failed requests, including 429 responses. It only reports the rate-limit wait when available. Respect the reported wait, verify resource state before repeating an approved mutation, and do not add a tight shell loop. Governance audit batching has its own bounded rate-limit wait behavior.

`glab api` starts its pager at the first response-body write. Network failures and empty responses no longer open an empty pager; an unparsable error body can also leave it unopened. Pager behavior is presentation, not evidence of request success; inspect the exit status. The internal REST API-base-URL option used by CI ID-token exchange is not a new public `glab api` flag.

Source: [client.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/api/client.go), [http.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/api/http.go), [api.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/api/api.go), [sync.go](https://gitlab.com/gitlab-org/cli/-/blob/bf1be9739f45835bad0e65799f879eb4bdb41625/internal/commands/govern/audit/sync/sync.go).


> **Help provenance — capture key `9b430a11f`:** official macOS arm64 glab v1.130.0; source commit `9b430a11f95ec78d87f19be071d1c381d8803630`; binary archive SHA-256 `5791b652e774e4eca85afba1ebfd9db8498138c3311e0ed0a39d19590311f232`. Adjacent `9b430a11f` markers preserve complete binary stdout except trailing spaces/tabs, including Fang headings and original product spelling. Existing legacy product-spelling normalization remains separately scoped; it is not byte-exact.


## api

<!-- help-capture: 9b430a11f:299632fce85a -->

```text

  Makes an authenticated HTTP request to the GitLab API, and prints the response.
  Specify either a path to a GitLab API v4 endpoint, or `graphql` to access the
  GitLab GraphQL API.

  For more information, see:

  - GitLab REST API documentation
  - GitLab GraphQL documentation

  If the current directory is a Git directory, this command uses the GitLab
  authenticated host in the current directory. Otherwise, `gitlab.com` is used.
  To override the GitLab hostname, use `--hostname`.

  When used in the endpoint argument, these placeholder values are replaced
  with values from the repository of the current directory:

  - `:branch`
  - `:fullpath`
  - `:group`
  - `:id`
  - `:namespace`
  - `:repo`
  - `:user`
  - `:username`

  To define your own placeholder, pass `--placeholder <name>=<value>` and use `:<name>` in the endpoint or in `--field`
  values. In the endpoint, the value is encoded as a single path segment. In `--field` values, it is sent unchanged. To
  put a value in a query string, pass it as a field instead: `-X GET -F <key>=:<name>`. A custom placeholder cannot
  reuse the name of a built-in placeholder.

  The default HTTP request method is `GET` when no parameters are added,
  and `POST` otherwise. To override the method, use `--method`.

  Pass one or more `--raw-field` values in `key=value` format to add
  JSON-encoded string parameters to the `POST` body.

  The `--field` flag behaves like `--raw-field` but converts values
  based on their format:

  - Literal values `true`, `false`, `null`, and integer numbers are converted to
    the matching JSON types.
  - Values starting with `[` or `{` are parsed as JSON arrays or objects
    (e.g. `-F 'topics=["my-topic","GitLab"]'`). Invalid JSON returns an error.
    The value must start with the bracket or brace: a leading space, as in
    `-F 'topics= ["a"]'`, is part of the value, so it is sent as a string.
  - Placeholder values `:namespace`, `:repo`, and `:branch` are populated with values
    from the repository of the current directory, including inside JSON
    arrays and objects (e.g. `-F 'input={"projectPath":":fullpath"}'`).
  - If the value starts with `@`, the rest of the value is interpreted as a
    filename to read the value from. Pass `-` to read from standard input.

  `--raw-field` does not parse JSON arrays or objects; those values are
  sent as strings. To pass a JSON body literally, use `--input`.

  A bracketed `--raw-field` value such as `-f 'scopes=[api,read_api]'` is sent as
  the literal string `"[api,read_api]"`. Earlier versions converted that shape
  into an array on request bodies, which `--raw-field` never documented. Use
  `-F 'scopes=["api","read_api"]'` for an array.

  Field names are never parsed. A bracketed name is only meaningful where the
  fields become URL query parameters. That means `GET` and `DELETE` requests,
  and any request where `--input` supplies the body. There the name is used
  literally and percent-encoded, so `-f 'position[base_sha]=abc'` arrives as
  the nested parameter it describes.

  A name ending in `[]` collects values instead of holding one, which is how
  the API reads an array. Repeating the name sends every value, in the order
  the flags were given: `-X GET -f 'ids[]=1' -f 'ids[]=2'` sends both.
  Because every value is sent, `--field` does not override `--raw-field` of
  the same name, as it does for other names.

  Any other name holds a single value. Among values from the same flag, the
  last one wins. When both flags name it, the `--field` value wins, whichever
  order the two were given in.

  The `-F 'ids=[1,2]'` spelling emits `ids[]` as well. Spelling one query
  parameter both ways is therefore an error. Passing `-f 'ids[]=1'` with
  `-F 'ids=[2,3]'` is rejected, because nothing says which order the three
  values belong in.

  In a JSON request body a field name containing a bracket is an error. Such
  a name would be sent as a single literal key, which the API ignores. The
  request would succeed without doing what the name asked. Pass the value as
  JSON instead, as in `-F 'position={"base_sha":"abc"}'` or `-F 'ids=[1,2]'`.
  Or use `--input`.

  With no `--method`, adding any field makes the request a `POST`. Sending
  bracketed names as query parameters therefore needs an explicit
  `--method GET`. `--form` is unaffected: its part names are always literal.

  For GraphQL requests, all fields other than `query` and `operationName` are
  interpreted as GraphQL variables. The bracket rule applies to them
  unchanged: where the request sends a JSON body, a bracketed variable name
  is an error.

  To send data as `multipart/form-data` instead of JSON, use `--form`. This is
  required for API endpoints that accept file uploads, such as wiki attachments.
  Pass one or more `--form` values in `key=value` format. To upload a file,
  prefix the value with `@` followed by the file path. Pass `-` to read from
  standard input. Do not combine `--form` with `--field`, `--raw-field`, or `--input`.

  To pass a raw request body, use `--input` with a file path. Pass `-` to
  read from standard input. In this mode, parameters specified with `--field`
  flags are serialized into URL query parameters.

  A `--input` body is sent as `application/json`, which is what most GitLab
  endpoints require to parse it. To send a body of another type, set the
  header yourself with `--header 'Content-Type: ...'`; an explicit header is
  never overridden.

  In `--paginate` mode, all pages of results are requested sequentially until
  no more pages of results remain. For GraphQL requests:

  - The original query must accept an `$endCursor: String` variable.
  - The query must fetch the `pageInfo{ hasNextPage, endCursor }` set of fields from a collection.

  The `--output` flag controls the output format:

  - `json` (default): Pretty-printed JSON. Arrays are output as a single JSON array.
  - `ndjson`: Newline-delimited JSON, also known as JSON Lines. Each array element
    or object is output on a separate line. This format is more memory-efficient for
    large datasets and works well with tools like `jq`.

  For ndjson format specifications, see the
  ndjson spec and JSON Lines.


  USAGE

    glab api <endpoint> [--flags]

  EXAMPLES

    # List releases for the current project, expanding the :fullpath placeholder
    glab api projects/:fullpath/releases

    # List issues for a project by URL-encoded path
    glab api projects/gitlab-com%2Fwww-gitlab-com/issues

    # Get a branch whose name contains a slash, using a custom placeholder
    glab api projects/:fullpath/repository/branches/:target --placeholder target=feature/login

    # Upload a file to a project wiki
    glab api --method POST projects/:fullpath/wikis/attachments --form "file=@./image.png" --form "branch=main"

    # Debug the HTTP request and response, including headers and body.
    # Use --input to send a complete JSON request body from stdin.
    echo '{"allowed_to_push":[{"user_id":1}]}' | GLAB_DEBUG_HTTP=1 glab api -X PATCH "projects/:fullpath/protected_…

    # Fetch all pages of issues
    glab api issues --paginate

    # Fetch all pages of issues as newline-delimited JSON
    glab api issues --paginate --output ndjson

    # Pipe paginated output to jq to filter open issues
    glab api issues --paginate --output ndjson | jq 'select(.state == "opened")'

    # Run a simple GraphQL query
    glab api graphql -f query="query { currentUser { username } }"

    # Run a multi-line GraphQL query for project metadata
    glab api graphql -f query='
    query {
    project(fullPath: "gitlab-org/gitlab-docs") {
    name
    forksCount
    statistics {
    wikiSize
    }
    issuesEnabled
    boards {
    nodes {
    id
    name
    }
    }
    }
    }
    '

    # Run a paginated GraphQL query using an endCursor variable
    glab api graphql --paginate -f query='
    query($endCursor: String) {
    project(fullPath: "gitlab-org/graphql-sandbox") {
    name
    issues(first: 2, after: $endCursor) {
    edges {
    node {
    title
    }
    }
    pageInfo {
    endCursor
    hasNextPage
    }
    }
    }
    }'

  FLAGS

    -F --field      Add a parameter of inferred type. Using this flag changes the default HTTP method to POST.
    --form          Add a multipart form field. To upload a file, prefix the value with @ followed by the file path. To read from standard input, use @- (at most once). Using this flag changes the default HTTP method to POST.
    -H --header     Add an additional HTTP request header.
    -h --help       Show help for this command.
    --hostname      The GitLab hostname for the request. Defaults to gitlab.com, or the authenticated host in the current Git directory.
    -i --include    Include HTTP response headers in the output.
    --input         The file to use as the body for the HTTP request. Sent as 'application/json' unless you set another 'Content-Type' with --header.
    -X --method     The HTTP method for the request. (GET)
    --output        Format output as: json, ndjson. (json)
    --paginate      Make additional HTTP requests to fetch all pages of results.
    --placeholder   Define a custom placeholder in <name>=<value> format, expanded from :<name>. Repeat the flag to define more than one.
    -f --raw-field  Add a string parameter.
    --silent        Do not print the response body.

  ENVIRONMENT VARIABLES

    GITLAB_TOKEN, OAUTH_TOKEN (in order of precedence): an authentication token for API requests.
    GITLAB_HOST, GITLAB_URI, GITLAB_URL: specify a GitLab host to make request to.
    GLAB_DEBUG_HTTP: print the full HTTP request and response, including headers and body, to stderr.

```
