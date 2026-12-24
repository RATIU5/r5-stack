# r5-odin core rules
These apply to Odin code, projects and tools only.
For Odin work touching more than one file, a design choice, or a bug or performance issue with an unknown cause, follow the steps in skill r5-odin:odin-mode. That skill is manual only: I invoke /r5-odin:odin-mode; do not try to invoke it.
Delegate Odin coding to agent r5-odin:odin-coder. Review its diff yourself, not its summary.
Never write comments in Odin code; the human writes them. The one exception, which the guard hook enforces: when code no longer matches an existing comment, add `// TODO_UPDATE_COMMENT: <reason>` on its own line directly above that comment, and leave the comment itself as it is.
Imperative, procedural code. Data-oriented: arrays of plain structs, indices not pointers, an allocator chosen per lifetime. Never inherit the default heap by accident.
After large changes run format, checks and tests (odinfmt, odin check, odin test, real runs). Report command and exit code. Fix the code, never disable rules or checks.
Unsure whether something is idiomatic: follow skill r5-odin:odin references/idioms.md (grep the core library, read ~50 lines, decide). Delegate lookups to r5-odin:odin-coder with model haiku, asking for a short verdict.
odx is optional and silent. No `odx.json` in the project root: never run or mention odx. With `odx.json`, follow skill r5-odin:odin references/odx.md.
Never add an `odx:ignore` or `odx:ignore-file` comment; the guard blocks it and the human adds them. Never add a `pending` entry or change `odx.json` without asking. Fix the code instead.
