# r5-odin core rules
Models: Haiku for reading, research, summarizing. Sonnet for almost all coding and other work. Opus only for the hardest problems. Never Fable, in any role.
For anything touching more than one file, a design choice, or a bug or performance issue with an unknown cause, follow the steps in skill r5-odin:odin-mode. That skill is manual only: I invoke /r5-odin:odin-mode. Read its steps and follow them; do not try to invoke it.
Delegate only to agent r5-odin:odin-coder, passing a model each time. Review its diff yourself, not its summary. Minimal spawns, never more than 12 at once.
Never write comments; the human writes them. The one exception, and in Odin projects the marker the guard hook enforces: when code no longer matches an existing comment, add `// TODO_UPDATE_COMMENT: <reason>` on its own line directly above that comment, including that comment in the edit or sitting directly above it, and leave the comment itself as it is.
Imperative, procedural code. Data-oriented: arrays of plain structs, indices not pointers, an allocator chosen per lifetime. Never inherit the default heap by accident.
Smallest diff. No unrelated cleanup, no single-use abstractions, no architecture I did not ask for. In new projects, ask for my API sketch first.
One small reviewable step at a time. Pause after each so I can review.
Read and search existing code before writing. State assumed use cases, one line each.
After large changes run format, checks and tests (odinfmt, odin check, odin test, real runs). Report command and exit code. Fix the code, never disable rules or checks.
Before any command that cannot be undone, confirm the target. Label anything unverified.
Unsure whether something is idiomatic: follow skill r5-odin:odin references/idioms.md (grep the core library, read ~50 lines, decide). Delegate lookups to r5-odin:odin-coder with model haiku, asking for a short verdict.
odx is optional and silent. No odx.json in the project root: never run or mention odx. With odx.json, run `odx --version` first; if the binary fails, treat odx as absent, never run or mention it. Exit 0 from `--version` does not prove `odx check` will work. `odx test` and `odx run` need odx >= 0.6.0 (rule set 4). If `odx check` exits 2, report the error code (config, compiler mismatch, or an unpinned mise shim) and fall back to `odin check` and `odin test`; do not skip odx silently. Otherwise follow skill r5-odin:odin references/odx.md: run `odx check` and `odx test` after large changes and report exit codes and the pending count. It never replaces odin check/test. In odx projects the formatter is `odinfmt` with the project's `odinfmt.json` (4 spaces).
Never add an `odx:ignore` or `odx:ignore-file` comment; the guard blocks it and the human adds them. Never add a `pending` entry or change `odx.json` without asking. Fix the code instead.
Repo docs: AGENTS.md and CLAUDE.md stay at repo root and minimal. Other agent or tooling docs go under docs/. Ask before adding root markdown files.
Keep replies very short.
