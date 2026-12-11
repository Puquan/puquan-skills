# Issue tracker: Gitea

Issues, specs, and pull requests for this repo live on Gitea. Use the [`tea`](https://gitea.com/gitea/tea) CLI as the primary interface (including `tea api` for REST endpoints). If an installed older `tea` lacks a subcommand or flag (check `tea <subcommand> --help`), fall back to Gitea's REST API (`/api/v1/repos/<owner>/<repo>/...` with `Authorization: token <token>` from the configured Gitea token environment variable).

## Repository target

- **Remote**: `<gitea-remote>`
- **Repo**: `<owner>/<repo>`

## Authentication & repo targeting

- If `tea` is missing from `PATH`, ask the user whether to help install it (using the current OS's package manager or official Gitea release installer) before falling back to the REST API.
- Configure a login once with `tea login add` (URL + access token; never store tokens in repo files). Check configured logins with `tea logins status` or `tea logins list`.
- When a repo has multiple remotes (for example a GitHub mirror alongside self-hosted Gitea), pass `--remote <gitea-remote>` or `--repo <owner>/<repo>` explicitly (prefer long flags, since `-r` collides with `--add-reviewers` in `tea pulls edit`) so writes never hit the wrong host.
- Confirm the target repository before the first issue or PR creation in a session when the repo is a fork or has multiple remotes.

## Conventions

- **Create an issue**: `tea issues create --title "..." --description "..."` (use `--description-file -` via stdin for multi-line bodies; add `--labels "a,b"` or `--assignees "user"` as needed). Check existing labels with `tea labels list`, and create missing labels with `tea labels create --name "<name>" --color "<hex>"` when permitted (otherwise omit unknown labels rather than failing creation).
- **Read an issue**: `tea issues <index> --comments` (for machine-readable JSON with full body and comments, use `tea api /repos/{owner}/{repo}/issues/<index>` and `tea api /repos/{owner}/{repo}/issues/<index>/comments`).
- **List issues**: `tea issues --state open --output json` (add `--labels "..."` and `--fields index,title,state,body,labels,assignees` when bodies or assignees are needed, since default fields omit them).
- **Blocking / dependencies**: Gitea supports native issue dependencies via `tea api`:
  - Add blocker (`<child>` depends on `<blocker>`): `tea api /repos/{owner}/{repo}/issues/<child>/dependencies -f owner=<owner> -f repo=<repo> -F index=<blocker>`
  - List dependencies: `tea api /repos/{owner}/{repo}/issues/<child>/dependencies` (any returned issue with `"state": "open"` means the ticket is still blocked).
  - Also include `Blocked by: #<n>` in the issue body when human readability or server permissions require a visible fallback.
- **Comment on an issue or PR**: `tea comment <index> "..."` for short notes, or `tea api /repos/{owner}/{repo}/issues/<index>/comments -F body=@-` via stdin for multi-line markdown (for example `code-review` reports).
- **Edit / apply or remove labels**: `tea issues edit <index> --add-labels "a,b"` / `--remove-labels "a"` (also supports `--add-assignees`, `--remove-assignees`, `--title`, and `--description-file -`).
- **Close an issue**: post the closing explanation first (`tea comment <index> "..."`), then close with `tea issues close <index>`. Gitea only auto-closes via `Closes #<index>` when a PR merges into the repository's default branch; after merging into a non-default branch (such as `dev` when `main` is default), explicitly comment and close each resolved issue.
- **Pull requests**:
  - Push the head branch to `<gitea-remote>` first (`tea` requires the branch to exist on the remote).
  - Create: `tea pulls create --title "..." --base <base> --head <branch> --description-file -` (add `--draft` for a draft PR—Gitea marks drafts with a `WIP: ` title prefix—and include one explicit `Closes #<index>` line per verified-complete issue).
  - Update body / mark ready: `tea pulls edit <index> --description-file -` (and `--ready` to strip the `WIP: ` draft prefix once verified).
  - List / view / checkout for review: `tea pulls --state open --output json`, `tea pulls <index> --comments`, `tea pulls checkout <index>`.
  - Comment / review notes: same as **Comment on an issue or PR** above.

## When a skill says "publish to the issue tracker"

Create a Gitea issue (applying blockers first so native dependencies and `Blocked by` references point to real issue numbers).

## When a skill says "fetch the relevant ticket"

Read the issue and its comments as in **Read an issue** above.
