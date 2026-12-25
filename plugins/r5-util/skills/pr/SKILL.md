---
name: pr
description: When the user calls it, create a draft pull request or update the open one, with a title and description written from the branch's commits and diff.
disable-model-invocation: true
---

# pr

## Limits
- Never merge, push or enable auto-merge.
- Always `--draft`. Go live only when the user's request says so: omit `--draft` on create, or run `gh pr ready` on the open PR.
- Creating needs no confirmation: the call is the permission. Editing an open PR needs a yes (Update).
- Keep drafts in `mktemp` files and delete them after. Write nothing into the working tree. The only repo write allowed is `git fetch`, which updates remote-tracking refs.
- Pass the title as one quoted argument to every command.

## Gather
Run `python3 -I <skill dir>/scripts/gather.py` from the repo, where `<skill dir>` is this skill's directory. It does the checks below and prints `KEY=value` lines, then the commits and diffstat against `origin/BASE`, and for an update the current PR body. Then read the diff.
1. `gh auth status`. `git branch --show-current`: empty is a detached HEAD. Either failure prints `STOP=<reason>` and exits 1: stop and say why. Otherwise `BRANCH=<branch>`.
2. `UNCOMMITTED=yes`: uncommitted changes are not in the PR. Say so, and continue.
3. Open PRs for BRANCH: `PR=none: create`, `PR=one: update` with `PR_NUMBER`, `PR_TITLE` and `PR_DRAFT`, or `PR=many: stop and ask which` with one `PR_CANDIDATE` line each.
4. `BASE`: the PR's base, else the default branch. Never assume `main`. The script fetches `origin BASE`; compare against `origin/BASE`.
5. `PUSHED=no`: stop and tell the user to run `git push -u origin HEAD`.

## Template
`TEMPLATE` is the first found of: `.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `docs/pull_request_template.md`, `pull_request_template.md`, a single file in `.github/PULL_REQUEST_TEMPLATE/`, else `templates/pull_request_template.md` from this skill. `ask:` lists several files there: ask which. `KNOPE=no`: drop its `"Changeset added"` checklist line, and do not drop the title check.

## Title
`type(scope): summary`, from the commits and the diff. Squash merge makes it the commit on the base branch. With a `lint:title` task, run `mise run lint:title -- "<title>"` and fix the title until it passes. Else use the rule in `docs/WORKFLOW.md`, else plain Conventional Commits.

## Body
Fill each template section from the commits and the diff, why before how. Remove the HTML comments. Delete a section marked "Delete" when it does not apply. Any other section the diff does not answer stays blank, except Linked issues, which says N/A with no issue. Never leave Testing blank: say what was run, or that nothing was. Tick a checklist line only for a check you ran or can see in the diff: the title after `lint:title` passes, the changeset after `mise run lint:changeset -- origin/BASE` passes (skip that command when the task does not exist), tests or docs only when the diff changes them. Never tick "Tests pass": do not run them.

## Update
1. Read the current body.
2. Text inside `<!-- keep -->` and `<!-- /keep -->` is copied unchanged, in place, or at the end when the new body has no matching spot. An unclosed marker: stop and ask.
3. Other existing text is input: carry forward what the commits still support, correct what they no longer match.
4. Show the title and a diff of the body. After a yes, `gh pr edit NUMBER --title "<title>" --body-file FILE`. A draft stays a draft, unless the user's request says to go live: then run `gh pr ready NUMBER`.

## Create
`gh pr create --draft --base BASE --title "<title>" --body-file FILE`, omitting `--draft` only when the user asked to go live. Print the PR URL.
