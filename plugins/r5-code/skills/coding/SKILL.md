---
name: coding
description: General practices for writing, changing or refactoring code in any language, building it without running it and without writing comments.
---

# Coding

Where the project or a language skill has a style or build rule, use it. The limits under Comments and Build still hold.

## Before writing
- Load the language's skill when one is installed, such as `r5-odin:odin` for Odin, for syntax, idioms and better code.
- Search for existing code that does the job, then read what you will change and its callers.
- State assumed use cases, one line each.
- In a new project, ask for the user's API sketch first.

## Writing
- Make the smallest diff. No unrelated cleanup, single-use abstractions or architecture nobody asked for.
- Choose the data layout from how the data is read and written, then write plain procedural code over it.
- Prefer the standard library and existing dependencies. Ask before adding one.
- Avoid needless work: repeated lookups in loops, copies and allocations nobody uses, unbounded growth.
- Handle each error where it can be acted on, otherwise pass it up with its cause. Never swallow one.
- Validate input where it enters the program.
- Fix the root cause. Never silence a compiler, linter or check to get a clean build.

## Comments
- Never write comments or docstrings, in code or tests.
- Leave existing comments as they are. When code no longer matches one, add `TODO_UPDATE_COMMENT: <reason>`, in the language's comment syntax, on its own line directly above it.

## Build
- Build or type-check everything you write, tests included, with a command that executes none of it.
- Test code compiles with, for example, `cargo test --no-run`, `go test -c -o /dev/null`, `odin build <dir> -build-mode:test` or `tsc --noEmit`.
- Never run tests or the program. Say they were not run.
- Where nothing compiles the language, run its syntax or type checker, or say the code is unchecked.

## Report
- Keep it short: files changed, build commands with exit codes, anything unverified, decisions the user must make.
