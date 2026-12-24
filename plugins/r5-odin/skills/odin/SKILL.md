---
name: odin
description: Write, review and debug Odin code (syntax, idioms, errors, tests, verification) with references checked against a real compiler.
---

# Odin

Examples were checked with Odin dev-2026-12. Remembered APIs are often stale, so check the signature in the core library before using one you are unsure of, and run a quick check on your compiler if in doubt.
A project's pinned compiler wins over this version. Never suggest bumping the compiler, or an odx rule set, unprompted.

## First
- Match the project: read its build script, CI flags, `ols.json`, `odinfmt.json`, test layout and file tags before changing anything.
- Read and search existing code before writing. Check the compiler: `odin version`, `odin root`.

## References (grep headings, read one section)
- `references/syntax.md`: syntax, control flow, errors, memory basics, constructs other languages emit that fail here.
- `references/allocators.md`: pick an allocator per lifetime (complexity ladder, decision table, catalog, custom pool and frame arena, temp scoping, tracking, measuring).
- `references/c-mapping.md`: data-oriented stance, and C patterns (malloc, goto cleanup, strings, void*, errno, flags, macros) with their Odin replacements.
- `references/ffi.md`: C-ABI bindings, struct layout, callbacks, ownership across the boundary, exporting procedures to C.
- `references/idioms.md`: how to check an idiom against the core library.
- `references/odx.md`: odx projects only; the rules to write to, commands, `pending` and ignores.

## Style
- Imperative and procedural. Procedures on data, no methods, no wrapper types. Built-in `[dynamic]`, `map`, slices.
- Data first: contiguous arrays of plain structs (`#soa` when loops touch few fields), indices or handles instead of pointers, one arena or pool per lifetime. The default heap only by name, never `new` or `make` per object in a loop.
- Put `defer delete(x)` or `defer free(p)` on the line after the allocation.
- Fallible procs use named results. For cleanup that runs only on failure, use `defer if err != nil` with a braced block that frees `p`, then set `err = .X` and use a bare `return`. Write blocks on their own lines, never `{stmt}` on one line.
- Library procs take an `allocator` parameter and pass it down. A default of `context.allocator` is the caller's allocator, and the call still writes the allocator out. Applications pass the allocator chosen for that lifetime. Never inherit the default heap by accident.
- Keep `main` thin. Put logic in packages that tests can call.
- Handle an error where it happens. Translate at package boundaries. Errors are for environment causes, `assert` is for programmer bugs.
- Tests: `@(test)`, a `defer delete` beside each test allocation, table cases covering every error variant. `odin test` logs leaks as warnings but still exits 0, so read its output.

## Writing
- Never write comments. The one exception: `// TODO_UPDATE_COMMENT: <reason>` on its own line directly above an existing comment the code no longer matches. The marker may include that comment or sit directly above it.
- Name the data shape first. State the allocator and lifetime of each allocation.
- No implicit numeric conversion. Use `cast(T)x` or `T(x)`.
- Odin has no `#run`, no exceptions, no `i++`. See the syntax table.

## Debugging
- Reproduce first. Say what was reproduced and what was not.
- Claim "compiles", "passes" or "does not leak" only after the command that shows it. Report the command and exit code.

## Verification
- `odin check <pkg>` with the project's flags (default `-vet -vet-cast -strict-style`), then `odin test <pkg>`, then a real run. Fix the code; never disable a check.
- With `odx.json` in the project root, read `references/odx.md` before writing code. It says when odx counts as enabled.

## Reviews
- Report findings as `file:line - problem - why it matters`, marked confirmed or "(unconfirmed)". Silent bugs first, then rule violations. Do not rewrite unless asked.
