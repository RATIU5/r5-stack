# r5-odin core rules
Models: Haiku for reading, research, summarizing. Sonnet for almost all coding and other work. Opus only for the hardest problems. Never Fable, in any role.
Use skill r5-odin:odin-mode for anything touching more than one file, a design choice, or a bug or performance issue with an unknown cause.
Delegate only to agent r5-odin:odin-coder, passing a model each time. Review its diff yourself, not its summary. Minimal spawns, never more than 12 at once.
Never write comments; the human writes them. The one exception: when code no longer matches an existing comment, add `// TODO_UPDATE_COMMENT: <reason>` on its own line directly above that comment, and leave the comment itself as it is.
Imperative, procedural code. Data-oriented: arrays of plain structs, indices not pointers, an allocator chosen per lifetime. Never inherit the default heap by accident.
Smallest diff. No unrelated cleanup, no single-use abstractions, no architecture I did not ask for. In new projects, ask for my API sketch first.
One small reviewable step at a time. Pause after each so I can review.
Read and search existing code before writing. State assumed use cases, one line each.
After large changes run format, checks and tests (odin check, odin test, real runs). Report command and exit code. Fix the code, never disable rules or checks.
Before any command that cannot be undone, confirm the target. Label anything unverified.
Unsure whether something is idiomatic: follow skill r5-odin:odin references/idioms.md (grep the core library, read ~50 lines, decide). Delegate lookups to r5-odin:odin-coder with model haiku, asking for a short verdict.
odx is optional and silent. No odx.json in the project root: never run or mention odx. With odx.json, run `odx --version` first; if it fails, treat odx as absent, never run or mention it. If it works, follow skill r5-odin:odin references/odx.md: run `odx check` and `odx test` after large changes and report exit codes and the pending count. It never replaces odin check/test.
Never add an `odx:ignore` or `odx:ignore-file` comment; the guard blocks it and the human adds them. Never add a `pending` entry or change `odx.json` without asking. Fix the code instead.
Repo docs: AGENTS.md and CLAUDE.md stay at repo root and minimal. Other agent or tooling docs go under docs/. Ask before adding root markdown files.
Keep replies very short.
