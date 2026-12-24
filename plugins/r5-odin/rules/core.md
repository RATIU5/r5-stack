# r5-odin core rules
These apply to Odin code, projects and tools only.
For Odin syntax, idioms, allocators, C mapping or FFI, use skill r5-odin:odin.
Never write comments in Odin code; the human writes them. The one exception, which the guard hook enforces: when code no longer matches an existing comment, add `// TODO_UPDATE_COMMENT: <reason>` on its own line directly above that comment, and leave the comment itself as it is.
Imperative, procedural code. Data-oriented: arrays of plain structs, indices not pointers, an allocator chosen per lifetime. Never inherit the default heap by accident.
Unsure whether something is idiomatic: follow skill r5-odin:odin references/idioms.md (grep the core library, read ~50 lines, decide).
odx is optional and silent. No `odx.json` in the project root: never run or mention odx. With `odx.json`, follow skill r5-odin:odin references/odx.md.
Never add an `odx:ignore` or `odx:ignore-file` comment; the guard blocks it and the human adds them. Never add a `pending` entry or change `odx.json` without asking. Fix the code instead.
