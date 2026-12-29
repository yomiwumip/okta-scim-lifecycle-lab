# Git and GitHub Workflow

This guide explains the commands used to version and publish this IAM lab. Run commands from the repository root unless stated otherwise.

## The three local Git areas

- **Working directory:** files you are editing.
- **Staging area (index):** changes selected for the next commit.
- **Repository history:** committed snapshots stored in the local `.git` database.

GitHub is the remote hosting service. Git is the version-control tool.

## Daily workflow

### 1. Check status

```powershell
git status
```

Shows the current branch and the state of changed, untracked and staged files. Run it before and after staging.

### 2. Inspect edits

```powershell
git diff
```

Shows line-level changes in tracked files that have not yet been staged. Use it to review edits before committing.

To inspect staged changes instead:

```powershell
git diff --staged
```

### 3. Stage changes

Stage one file:

```powershell
git add README.md
```

Stage all eligible changes under the current directory:

```powershell
git add .
```

Staging selects what will be included in the next commit. Check `.gitignore` and `git status` before using the broad form.

### 4. Commit

```powershell
git commit -m "Document SCIM lifecycle implementation"
```

Creates a local snapshot of staged changes with a descriptive message. A commit does not automatically upload anything to GitHub.

### 5. Push

```powershell
git push
```

Uploads local commits to the configured upstream branch. For the first push of a branch, set upstream tracking:

```powershell
git push -u origin main
```

## Remote repository commands

### View remote URLs

```powershell
git remote -v
```

Shows the remote aliases and their fetch/push URLs. This lab uses `origin` for the GitHub repository.

### Add a remote

```powershell
git remote add origin https://github.com/yomiwumip/okta-scim-lifecycle-lab.git
```

Associates the local repository with the named GitHub remote. Run once when the remote has not already been configured.

### Fetch remote history

```powershell
git fetch origin
```

Downloads remote commits and updates remote-tracking references such as `origin/main`. It does not merge those changes into the current local branch.

### Pull remote changes

```powershell
git pull origin main
```

Fetches and integrates the remote main branch into the current branch. Review merge conflicts if Git reports them.

When two repositories were created independently and have unrelated initial commits, Git may require:

```powershell
git pull origin main --allow-unrelated-histories
```

This permits Git to merge the two histories. It should be used only when that is genuinely the situation.

## Branch and history commands

### List branches

```powershell
git branch
```

Lists local branches and marks the current branch.

### Rename the current branch

```powershell
git branch -M main
```

Renames the current branch to `main`. The capital `-M` forces the rename if the destination branch name already exists locally.

### View commit history

```powershell
git log --oneline
```

Shows a compact history of commit IDs and messages.

## Initialise a new local project

```powershell
git init
git status
git remote add origin https://github.com/yomiwumip/okta-scim-lifecycle-lab.git
git fetch origin
```

- `git init` creates the local `.git` repository metadata.
- `git status` confirms the repository and shows untracked files.
- `git remote add origin` stores the remote URL under the shortcut name `origin`.
- `git fetch origin` downloads the remote branch history.

## Merge message editor

If Git opens Vim to request a merge commit message:

1. Press `Esc` to leave insert mode.
2. Type `:wq`.
3. Press `Enter`.

This writes the merge message and exits the editor. Use `:q!` only to exit without saving; that aborts the editor action and may leave the merge incomplete.

## Security checks before staging

Confirm that local secrets and generated Terraform artefacts are excluded:

```gitignore
.env
.venv/
__pycache__/
*.pyc
.terraform/
*.tfstate
*.tfstate.*
*.tfplan
terraform/terraform.tfvars
```

Never commit bearer tokens, passwords, API keys, local state files or plan files.

## Suggested commit message style

Use short messages that explain the change:

- `Add SCIM user deactivation handling`
- `Document Terraform deployment configuration`
- `Add lifecycle validation evidence`
- `Improve bearer token authentication tests`

A good commit represents one logical change and makes the project history easier to understand.
