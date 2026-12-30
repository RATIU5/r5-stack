# Changelog

All notable changes to the plugins in this repository are recorded here, newest first, in one list. Each heading names its plugin and version. Plugins are versioned on their own in `plugin.json`, and a plugin's version changes only when that plugin changes. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [r5-aim 0.1.0] - 2026-12-29

### Added
- r5-aim: a new plugin with three skills. `principles` keeps a project's ranked decision rules, `goals` keeps measurable success criteria, and `vet` gives a verdict on a new idea from the cheapest check that could prove it wrong.
- r5-aim: a session hook that, in a project with `docs/PRINCIPLES.md` or `docs/GOALS.md`, tells Claude to read them before deciding a tradeoff.

## [r5-test 0.1.0] - 2026-12-24

### Added
- r5-test: a new plugin with a `test-commit` skill. It runs a project's tests against a commit in a temporary worktree, explains failures without editing code, and can skip commits it has already tested.

## [r5-bootstrap 0.7.0] - 2026-12-24

### Removed
- r5-bootstrap: the session hook and all its rules. The plugin is now only the skill.
- r5-bootstrap: the skill no longer adds AI rules to a repository. It never creates or edits `AGENTS.md`, `CLAUDE.md` or other agent instruction files.

## [r5-odin 0.3.0] - 2026-12-24

### Removed
- r5-odin: the `odin-coder` agent and the `odin-mode` skill. Use `r5-code`, whose `coding` skill loads `r5-odin:odin` for Odin work.
- r5-odin: the instructions to run tests and programs. The plugin asks for build checks only; `r5-test` runs tests.
- r5-odin: the general coding advice that `r5-code` covers.

## [r5-code 0.1.0] - 2026-12-24

### Added
- r5-code: a new plugin with a `coding` skill for general practices and a `coder` agent. Both write code without comments, and build it, tests included, without running it.

## [r5-util 0.2.2] - 2026-12-24

### Changed
- r5-util: the `pr` skill gathers its preflight facts with `scripts/gather.py`.
- r5-util: `improve-context` has a shorter description and tighter text.

### Removed
- r5-util: the unused `rules/core.md`.

## [r5-bootstrap 0.6.2] - 2026-12-24

### Changed
- r5-bootstrap: Odin projects get `odinfmt` and an `odinfmt.json` that matches odx 0.6.0, with a new template, updated task commands and updated `.gitignore` lines.
- r5-bootstrap: the audit parts table moved to `references/migrate.md`.

### Fixed
- r5-bootstrap: fixes to the release, promote, CI, label-pr and prepare-release workflows, the changeset and label scripts, and the migrate commands.

## [r5-odin 0.2.1] - 2026-12-24

### Changed
- r5-odin: the AI never writes comments. The one exception is `// TODO_UPDATE_COMMENT: <reason>` on the line above an existing comment the code no longer matches. The `TODO-UPDATE-COMMENT` form and its `// ---` line are no longer allowed.
- r5-odin: odx guidance is updated for odx 0.6.0 and moved to `references/odx.md`: the rules to write to, `odinfmt`, `odx test` and `odx run`, and reporting the `pending` count.

### Fixed
- r5-odin: the guard blocks new `// odx:ignore` and `// odx:ignore-file` comments, including in odx projects, where it let them through. Existing ones can stay. The human adds new ones.

### Removed
- r5-odin: rules that are not about Odin: model choice, diff size, pacing, reading before writing, irreversible commands, repo docs and reply length. The guard no longer blocks Fable agent calls. The remaining rules apply to Odin work only.

## [r5-odin 0.2.0] - 2026-12-22

### Removed
- r5-odin: all git handling. The guard no longer blocks `git` or `gh` commands, and the rules, the `odin-mode` skill and the `odin-coder` agent no longer say anything about commits or pull requests. The plugin only deals with Odin code and tools.

## [r5-odin 0.1.7] - 2026-11-13

### Fixed
- r5-odin: the guard blocks `git commit`, `push` and the other protected git commands only in Odin projects. Elsewhere they run normally. Odin detection is shared with the session start hook.

## [r5-util 0.2.1] - 2026-11-08

### Changed
- r5-util: the `pr` template has sections for why, what changed, linked issues, testing, breaking changes, risk and rollback, and reviewer notes, plus a checklist. The skill removes the template comments and deletes sections that do not apply.

## [r5-bootstrap 0.6.1] - 2026-11-08

### Changed
- r5-bootstrap: no longer creates a PR template. The template lives only in `r5-util:pr`.

## [r5-util 0.2.0] - 2026-11-08

### Changed
- r5-util: the plugin r5-chore is renamed to r5-util. Install it as `r5-util@r5-stack`.
- r5-util: skill `pr`, moved from r5-bootstrap `r5-pr`. The user calls it as `r5-util:pr` to create a draft PR, or update the open one.

## [r5-bootstrap 0.6.0] - 2026-11-08

### Removed
- r5-bootstrap: skill `r5-pr`, now `r5-util:pr`.

### Changed
- r5-bootstrap: the rules, docs and checks point to `r5-util:pr`.

## [r5-odin 0.1.6] - 2026-11-08

### Changed
- r5-odin: the PR rule points to `r5-util:pr`.

## [r5-chore 0.1.1] - 2026-11-08

### Added
- r5-chore: new plugin for chore skills, with skill `improve-context` to audit and improve LLM context docs.
- r5-chore: `rules/core.md` with the shared core rules. It is a reference file and is not injected by a hook.

### Changed
- r5-chore: the skill never uses or suggests Opus unless the user asks for it by name, never uses Fable, and never forks agents.
- r5-chore: the skill measures characters with `wc -m`, states the size limit once, merges the analysis categories into six, and writes the plan and backups to a `mktemp -d` directory.

## [r5-odin 0.1.5] - 2026-11-06

### Changed
- r5-odin: the guard no longer blocks `gh pr create`, so `r5-bootstrap:r5-pr` can open a draft PR. `gh pr merge` stays blocked.

## [r5-bootstrap 0.5.0] - 2026-11-06

### Added
- r5-bootstrap: skill `r5-pr`, which the user calls to create a draft PR, or update the open one, from the branch's commits and diff. It uses the repo's PR template, else a bundled default.

### Changed
- r5-bootstrap: the PR rules allow opening a PR through `r5-pr`, as a draft, and editing one with the user's permission. Pushing and merging stay with the user.
- r5-bootstrap: the PR template for new repos now comes from `r5-pr`.

## [r5-bootstrap 0.4.1] - 2026-11-05

### Fixed
- r5-bootstrap: the allowlist `.gitignore` anchors every root-file line, so it no longer re-includes files inside `node_modules`, `dist` and tool folders; the migrate recipe derives file-type patterns instead of directory globs.
- r5-bootstrap: `check-changeset.sh` needs a deleted changeset plus added `CHANGELOG.md` lines, not any `CHANGELOG.md` edit.
- r5-bootstrap: the commit-msg hook fails without mise; `lint-commit.sh` rejects no arguments and a trailing period.
- r5-bootstrap: `WORKFLOW.md` no longer claims checks block merges before the ruleset exists.

### Added
- r5-bootstrap: ruleset detection, own-CI-job rewrite rule, hand-installed hook migration, `deps` sources and outputs, `gh auth token` for local changelog runs, proprietary license and CODEOWNERS team checks.

## [r5-bootstrap 0.4.0] - 2026-11-05

### Added
- r5-bootstrap: record the changelog locally in the feature PR with `mise run changelog`; `check-changeset.sh` passes a PR that changes a `CHANGELOG.md`.
- r5-bootstrap: changelog-only mode, opt-in `[release_notes]` links to PRs or commits, and first-version seeding with `--override-version`.

### Changed
- r5-bootstrap: `release.yml` runs on every push and releases any version with no tag, instead of keying on the commit subject.
- r5-bootstrap: Knope workflows run `mise run fmt` after `PrepareRelease`. The `changeset` check no longer exempts the release PR.

## [r5-bootstrap 0.3.0] - 2026-11-05

### Changed
- r5-bootstrap: the SessionStart hook injects the core rules in every repo, including new ones with no `mise.toml`.
- r5-bootstrap: CI checks the PR title (`pr-title`) instead of every commit. The commit-msg hook and title check skip Revert, merge, fixup and squash commits through `scripts/lint-commit.sh`.
- r5-bootstrap: hand-off lists the real CI job names, allows merge commits when a staging branch exists, offers GitHub App tokens, and drops the commit message ruleset and tag restriction advice.
- r5-bootstrap: `prepare-release.yml` skips when no changeset exists and passes the pre-release label through `env`. `assets` is per component. Deploy secrets are mapped into the deploy step.
- r5-bootstrap: Odin setup pins `ols` for `odinfmt`. Knope notes now match tested behavior (pre-release keeps changesets, `$version` works with one package).

### Fixed
- r5-bootstrap: the release trigger matches the commit subject only. The pre-release input no longer fails actionlint, the pending-changeset check ignores `.changeset/README.md`, release and prepare-release share one concurrency group, and `prepare-release` runs only on `BRANCH`. PR titles reject `Revert "..."` and uppercase types; local commits still allow them. The commit hook skips quietly without mise.
- r5-bootstrap: `.gitignore` allowlist covers docs, README, LICENSE, `.editorconfig`, `AGENTS.md` and per-language source files.

### Changed
- r5-bootstrap: condensed `SKILL.md` and the references (each fact now lives in one file), batched all questions into one message, and made migrate ask before overwriting `.gitignore`. The release PR is exempt from `pr-title`, since Knope titles it `chore: prepare release`. The migrate flow now handles `core.hooksPath`, husky 9, Keep-a-Changelog headings, old tag formats, a missing lockfile and a stale required check.
- r5-bootstrap: commit messages and PR titles must have a scope (`feat(api): x`). `feat: x` is rejected by the hook and the `pr-title` check.

### Added
- r5-bootstrap: `references/migrate.md`, one flow to migrate a repo that has part of the stack or update one set up earlier. The audit classes each part `present`, `partial`, `different` or `missing`, diffs files against the templates, and asks part by part before changing existing files. An existing `.gitignore` is converted to the allowlist form.
- r5-bootstrap: the `changeset` check skips PRs created by bots and apps. People and agents still need a changeset. The skill, rules and WORKFLOW.md state that only a person merges and that auto-merge stays off.
- r5-bootstrap: `docs/WORKFLOW.md` template (commits, PRs, changesets, checks, release) with an `AGENTS.md` or `CLAUDE.md` pointer, a required `changeset` CI check, PR labels by title type, a stale PR workflow, and `merge_group` support. Tests assert the doc matches the CI jobs and mise tasks, and actionlint checks the rendered workflows.
- r5-bootstrap: `docs` and `chore` changeset types, `core.hooksPath` handling, a guard for repos without commits, and a `pnpm` pin that follows `packageManager`.
- r5-bootstrap: `.editorconfig`, opt-in Renovate config, and handling for a missing `origin`, existing tags, existing commit hooks and non-GitHub remotes.

## [r5-bootstrap 0.2.0] - 2026-11-04

### Changed
- BREAKING: plugin and skill `r5-pipeline` renamed to `r5-bootstrap`, and the tests moved to `tests/r5-bootstrap`. Reinstall with `/plugin install r5-bootstrap@r5-stack`. The version stays 0.2.0.
- The skill audits the repo first, prints each part as present, missing or skipped, and sets up only what is missing. It asks for language, package manager and project kind only when none exists and the prompt names none, and uses defaults for the rest.
- The skill researches a tool's `--help` before writing its config.
- The hand-off follows a fixed template in `references/handoff.md`.

### Added
- `references/repo.md`: small README, LICENSE on request, PR template and `SECURITY.md` for public repos.
- Node projects default to the oxc toolchain (`oxlint`, `oxfmt`, plus `tsc --noEmit` for TypeScript). Odin projects get `odinfmt` and optional `odx`.
- The skill asks whether the repo is solo or team and writes `.github/CODEOWNERS`. Solo repos own everything; team repos can narrow ownership of `.github/` and `mise.toml`.

### Changed
- The ruleset hand-off requires code owner review for teams only, since a solo author cannot approve their own PR.
- Core rules: never commit, push or merge unprompted and never ask first. Commit without confirmation when told. End finished work with a review-and-commit suggestion, a short commit message, and a split suggestion for large changes.

## [r5-odin 0.1.4] - 2026-11-04

### Changed
- Core rules: never commit, push or merge unprompted and never ask first. Commit without confirmation when told. End finished work with a review-and-commit suggestion, a short commit message, and a split suggestion for large changes.

## [r5-pipeline 0.1.1] - 2026-11-04

### Changed
- The skill checks `gh` as well as mise and git, detects the default branch from the remote, and asks before replacing existing release tooling.
- Changesets are written by hand, because `knope document-change` and `knope --generate` are interactive.
- The setup check lints a bounded commit range, so repos with older history pass.
- `RELEASE_TOKEN` is a personal access token, since GitHub App tokens expire after an hour.
- The hand-off no longer sets a tag rule on `production`, which blocked `promote.yml` dispatched from a branch.
- `build` leaves only files in `dist/`. Components with nothing to ship drop the attest and asset steps.
- `promote.yml` verifies the attestation against `release.yml`. `ci.yml` passes the base branch through `env`. `staging.yml` sets `TAG`.
- The session hook stops looking for `mise.toml` at the git root.
- Regex version files keep the pre-release suffix, so beta versions no longer corrupt `VERSION`.
- Deno lists only `deno.json` as a version file. Node is pinned to the LTS. npm and bun deploy commands are spelled out.
- Workflows set permissions per job, disable credential persistence where nothing pushes, and no longer cancel a running staging deploy.
- The setup check no longer lints a commit range that may not exist.

## [r5-pipeline 0.1.0] - 2026-11-04

### Added
- Skill `r5-pipeline`: release and CI/CD setup on GitHub with mise, Knope changesets, cocogitto commit checks and GitHub Actions, for any language. Covers pre-releases, staging branches, deploy and promotion, and a hand-off list of GitHub settings.
- References for the pipeline flow, mise, Knope, GitHub, Node, Bun, Deno, Cloudflare Workers and Odin.
- Templates for `knope.toml`, `cog.toml`, `.gitignore` and the ci, prepare-release, release, promote and staging workflows.
- Core rules, injected at session start inside projects that have `mise.toml` or `knope.toml`.
- Tests in `tests/r5-pipeline`.

## [r5-odin 0.1.3] - 2026-11-01

### Fixed
- The git guard no longer denies a command that only mentions a git command inside quotes, a quoted heredoc or a here-string. Real commands after a heredoc, inside `$( )` or inside `sh -c` are still denied.

## [r5-odin 0.1.2] - 2026-11-01

### Added
- Guard hooks also deny `git pull`, `git rebase`, `git cherry-pick`, `git revert`, `git am`, `gh pr merge` and `gh pr create`.
- Structural test for manifests, frontmatter, size limits and versions, and an opt-in end-to-end script that checks the hooks in real `claude -p` sessions.

### Changed
- The delegation rules call `odin-coder` with an explicit model, and use model haiku for lookups.
- odx guidance uses `odx explain <rule>` and `odx check --max-findings`.
- The PreToolUse matcher is anchored.
- `syntax.md` no longer shows `fallthrough` in its switch example, and the `ffi.md` export examples use a neutral symbol prefix.

## [r5-odin 0.1.1] - 2026-11-01

### Changed
- Core rule "Short replies." is now "Keep replies very short."

## [r5-odin 0.1.0] - 2026-10-31

### Added
- Skill `odin` with references for syntax, allocators, C mapping, FFI and idiom checks against the core library.
- Skill `odin-mode`, a manual-only working procedure for multi-file changes, design choices and bugs with an unknown cause.
- Agent `odin-coder` for delegated Odin coding, pinned to Sonnet at high effort.
- Core rules, injected at session start only inside Odin projects.
- Guard hooks that deny `git commit`, `git push` and `git merge`, deny newly added comment lines in `.odin` edits, and deny the Fable model on Agent calls.
- Optional odx support. odx is used only when the project root has `odx.json` and `odx --version` succeeds.
- Hook tests and an `odin test` suite for the allocator reference.

[Unreleased]: https://github.com/RATIU5/r5-stack/commits/main
[r5-test 0.1.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-test
[r5-bootstrap 0.7.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-bootstrap
[r5-odin 0.3.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
[r5-code 0.1.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-code
[r5-util 0.2.2]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-util
[r5-bootstrap 0.6.2]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-bootstrap
[r5-odin 0.2.1]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
[r5-odin 0.2.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
[r5-odin 0.1.7]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
[r5-util 0.2.1]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-util
[r5-bootstrap 0.6.1]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-bootstrap
[r5-util 0.2.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-util
[r5-bootstrap 0.6.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-bootstrap
[r5-odin 0.1.6]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
[r5-chore 0.1.1]: https://github.com/RATIU5/r5-stack/tree/973cbb8/plugins/r5-chore
[r5-odin 0.1.5]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
[r5-bootstrap 0.5.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-bootstrap
[r5-bootstrap 0.4.1]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-bootstrap
[r5-bootstrap 0.4.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-bootstrap
[r5-bootstrap 0.3.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-bootstrap
[r5-bootstrap 0.2.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-bootstrap
[r5-odin 0.1.4]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
[r5-pipeline 0.1.1]: https://github.com/RATIU5/r5-stack/tree/7754931/plugins/r5-pipeline
[r5-pipeline 0.1.0]: https://github.com/RATIU5/r5-stack/tree/7754931/plugins/r5-pipeline
[r5-odin 0.1.3]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
[r5-odin 0.1.2]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
[r5-odin 0.1.1]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
[r5-odin 0.1.0]: https://github.com/RATIU5/r5-stack/tree/main/plugins/r5-odin
