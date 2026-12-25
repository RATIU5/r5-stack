---
name: test-commit
description: Run a project's tests against a commit in a temporary git worktree and explain any failures, without changing code.
---

# test-commit

## Limits
- Never edit code, tests or config, and never commit. Report and stop.
- Testing a commit runs its code. Test only commits the user made or named. Ask before testing someone else's branch or pull request.

## Run
1. Commit: the one the user named, else `HEAD`. Uncommitted changes are not tested; say so when there are any.
2. Command: the project's own test command, from the user, else its task file, CI workflow or docs. None found: ask.
3. The worktree holds only tracked files, so gitignored files such as `.env` are absent. Put any setup in the command, such as `pnpm install --frozen-lockfile && pnpm test` or `git submodule update --init && make test`.
4. `python3 -I <skill dir>/scripts/run.py "<command>" --ref <commit>`, from the directory the command runs in. `--timeout <seconds>` defaults to 1800.
5. It prints `COMMIT`, `RESULT`, `EXIT`, `LOG` and the end of the output. Read the log file when the end does not show the cause.

A tool that refuses the new directory, such as `mise` with an untrusted config, is a setup failure. Say so; do not trust it yourself.

## Periodic runs
Add `--new`: a commit already tested with the same command prints `RESULT=skipped`. If `PREVIOUS_EXIT` is not `0`, report that earlier failure; otherwise say nothing changed and stop. The user schedules it, for example `/loop 30m /r5-test:test-commit`.

## Report
- Passed: the commit, the command and the exit code, in one line.
- Failed or timeout: each failing test with `file:line`, the message, and the likely cause marked as a guess unless the code shows it. Say whether it looks like a test failure, a build failure or a setup failure.
