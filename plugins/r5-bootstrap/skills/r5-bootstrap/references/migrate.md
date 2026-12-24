# Migrate and update

One flow for a new repo, a repo with part of the stack, and a repo set up by an earlier run. The end state is the same: every part of the audit table complete or `skipped (reason)`.

## Audit parts
| Part | Present when |
|---|---|
| Source and toolchain | a language manifest or source files; `mise.toml` |
| `.gitignore` | allowlist form (`*` first, then `!` lines) |
| README, LICENSE | `README*`, `LICENSE*` exist; LICENSE only when the user names one |
| CODEOWNERS | `.github/CODEOWNERS` |
| `.editorconfig` | file exists |
| `SECURITY.md` | exists; offer only for a public repo |
| Renovate | `renovate.json`; add only when the user says yes. An existing Dependabot config counts as `different` |
| Workflow doc | `docs/WORKFLOW.md`, and `AGENTS.md` or `CLAUDE.md` points to it |
| Commit and PR checks | `cog.toml`, `scripts/lint-commit.sh`, `scripts/check-changeset.sh`, a working commit-msg hook, `pr-title` and `changeset` jobs |
| Release | `knope.toml`, `release.yml`, `prepare-release.yml`; changelog-only: `knope.toml` with a `changelog` workflow |
| Housekeeping | `label-pr.yml`, `stale.yml` |

## Mode
- Nothing exists: set up every part (`SKILL.md` Set up).
- Some parts exist or are incomplete: migrate.
- Everything exists and the user asks to update: same steps as migrate. The templates are the reference.

## Compare
Run in bash. `T` is this skill's `templates/` folder.
```
T=<skill dir>/templates; B=<branch>; O=<owner>; R=<repo>
render() { sed -E "s/@SHA//; s/BRANCH/$B/g; s/OWNER/$O/g; s/REPO([^A-Z]|$)/$R\\1/g" "$1"; }
diff <(sed -E 's/@[0-9a-f]{40}//' .github/workflows/ci.yml) <(render $T/workflows/ci.yml)
```
Repeat for every managed file: workflows, `knope.toml`, `cog.toml`, `scripts/*`, `docs/WORKFLOW.md`. Project values (component names, `versioned_files`, deploy steps) differ on purpose. Class each part:
- `present`: matches the template apart from project values.
- `partial`: lacks a job, step, task, key or section the template has.
- `different`: does the same job another way (another hook manager, release tool, CI).
- `missing`: absent.

Print the table, then work part by part. Do replacements first and `.gitignore` last.

## Ask along the way
Send one message listing every `partial` and `different` part with the diff or gap, the options (keep, merge, replace) and a default for each. Apply nothing until the user replies; a reply of "defaults" accepts them. Never ask about `present` or `missing` parts. Defaults:
- Branch `chore/bootstrap`: yes. Staging files with `git add` or `git rm` is allowed; never commit, push or open a PR.
- `core.hooksPath` set without a manager: write `commit-msg` in that directory running `mise x -- sh scripts/lint-commit.sh --file "$1"`.
- Hook manager (husky, lefthook, pre-commit): keep it and add the check inside it. Husky: write `.husky/commit-msg` (not the generated `.husky/_`), executable. Lefthook: a `commit-msg` entry. pre-commit: a local hook. Replace the `cog install-hook` lines in `docs/WORKFLOW.md` and hand-off section 6 with the manager's install step.
- commitlint: replace (two commit checkers conflict). Remove its config, devDependencies and scripts.
- Release tool already present (release-please, semantic-release): ask. Default keep it and mark Release `skipped (kept <tool>)`. If replaced, remove its config, workflow, devDependencies, scripts and lockfile entries.
- Hand-installed `.git/hooks/<name>` (no manager, clones never get it): move its body to `scripts/<name>.sh`, add `[git_hooks.<name>] script = 'sh scripts/<name>.sh'` to `cog.toml`, back up the old hook, run `mise x -- cog install-hook --all --overwrite`, and use `--all` in `docs/WORKFLOW.md` and hand-off section 6.
- Old cog hook: `mise x -- cog install-hook --overwrite commit-msg`, then prove a bad message fails. Existing clones rerun it.
- An existing CI job that does the work of `check` (for example `test`): do not duplicate it. List their job name as the required check in the hand-off. Warn before renaming a job a ruleset requires.
- Repo visibility unknown (`gh` cannot see the repo): ask; default private, which drops attest and `assets`.
- Tags: Knope cannot keep `vX.Y.Z` with `[packages.<name>]`. Default: new format, and alias tags for the latest version (`git tag <name>/vX.Y.Z vX.Y.Z^{}`) for the user to push. Without them `knope release` re-releases the current version.
- `.gitignore`: show the diff against the allowlist and convert (below). Default convert.
- Dependabot config present: offer Renovate instead (`references/repo.md`). Default keep Dependabot; its bot PRs are exempt from `changeset`, and its titles need `commit-message.prefix: "chore(deps)"` to pass `pr-title`.
- Start each component at its latest tag's version in `versioned_files`. No tags, date-based versions or none: ask for the starting version. An existing production app starts at `0.0.0`; seed it once with `knope changelog --override-version <x.y.z>` (below 1.0.0 even `major` bumps only the minor number).
- No lockfile: ask to run `<pm> install` once so the user commits it.
- A bootstrap PR itself needs a changeset: write `.changeset/bootstrap.md` with `<component>: chore`. Default yes.
- Pinned tool versions in `mise.toml`: never update unasked.
- A deploy script that already exists is not a known deploy target. Ask, or skip `deploy`.

## Part rules
- **Workflows we manage** (an earlier template of ours): the template wins; show the diff. A job the old template had and the new one lacks (`commits`): show it, default replace, name the replacement. Say when a dropped job did work, such as a build step.
- **The user's own workflow**: add the missing jobs under the template ids (`pr-title`, `changeset`, `check`), keep their jobs. These top-level keys change how their jobs run, so show them and ask: `pull_request.types` including `edited`, `merge_group`, `env.MISE_LOCKED`, `permissions`, `concurrency`. Add `if: github.event.action != 'edited'` to their jobs. Reuse the user's SHA for an action they already pin. After asking, rewrite their inline commands as `mise run` tasks (extra checks go into the nearest task), hoist step `env` to the job, and set `persist-credentials: false` on `actions/checkout`. Flag branch-name conditions; never carry them over silently.
- **mise tasks**: add missing tasks with `mise tasks add`. Never rename existing tasks; map the template step to the existing one.
- **knope.toml**: add missing keys (`extra_changelog_sections`, `[release_notes]`, the `changelog` workflow, other workflows, `assets` when a `build` task exists). Check every regex `versioned_files` entry against the one in `references/knope.md`; fix a missing suffix group. Keep existing packages and versions. With existing history `knope --validate` works at once.
- **CHANGELOG.md**: Knope inserts a release above the first `## X.Y.Z (date)` heading. Rewrite `## [X.Y.Z] - date` headings to that form after showing the lines. Date-headed entries (`## 2026.10.01`) need no rewrite: Knope inserts `## X.Y.Z (date)` above them and leaves them untouched. Convert an `[Unreleased]` or `## Unreleased` section into `.changeset/*.md` files, one per bullet (`# <short title>`, the bullet as the body), then remove it.
- **`.changeset/README.md`**: Knope fails on a file without front matter. Ask; default delete.
- **README, LICENSE, CODEOWNERS**: never overwrite. Add missing sections after asking.
- **`docs/WORKFLOW.md`**: merge missing sections after asking; keep the project's own.
- **`.gitignore`** (last): convert to the allowlist form.
  A pure allowlist has `*`, `!*/` and only `!` lines, no deny lines. Delete nested `.gitignore` files that only deny.
  1. Copy `templates/gitignore` over `.gitignore`, then add the language lines from `references/lang-*.md`.
  2. Add every tracked file it hides, anchored. Root files: `git ls-files | git check-ignore --no-index --stdin | grep -v / | sed 's|^|!/|' >> .gitignore`. Folders: open a whole folder (`!/.github/**`) only when it holds no generated output. Otherwise add file types from what is tracked: `git ls-files | git check-ignore --no-index --stdin | grep / | cut -d/ -f1 | sort -u | while IFS= read -r d; do git ls-files "$d" | sed -n 's/.*\.\([A-Za-z0-9]*\)$/\1/p' | sort -u | sed "s|^|!/$d/**/*.|"; done >> .gitignore`.
  3. Repeat the `check-ignore` command; it must print nothing. Add leftovers by hand.
  4. `git status --porcelain --untracked-files=all` must list no generated files. Ask only if it lists untracked files that may be wanted.
  5. Formatters and linters read `.gitignore`: rerun `fmt` and `lint`.

## Finish
Re-run the audit. Then hand off (`references/handoff.md`): list the new required checks and tell the user to remove stale ones (`commits`) from the ruleset. `lint:changeset` needs `origin/<base>` and committed changesets.
