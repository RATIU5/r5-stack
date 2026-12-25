# odx projects

For projects with `odx.json` in the project root where `odx --version` runs. Otherwise never run or mention odx. If the binary fails, treat odx as absent. Exit 0 from `--version` does not prove `odx check` will work. `odx test` and `odx run` need odx >= 0.6.0 (rule set 4). Checked with odx 0.6.0 (rule set 4, `version: 4`, compiler `dev-2026-12-nightly:709b1cf`); `odx explain <rule>` on the installed release wins over this page.

## Write code that passes
- Pass every allocator argument explicitly, including `delete`, `append` helpers you write and test code. `context.allocator` is fine when it is written out.
- Use fixed-width integers (`i32`, `u64`) in your own declarations. `int` and `uint` are findings.
- Handle every error result. For `#optional_allocator_error` calls such as `append` and `make`, bind the error, `or_return` it, or discard it visibly with `_ =`.
- Name each constant limit in an `assert` or `#assert` that states what it must satisfy.
- A proc with several index, arithmetic or dereference operations needs an `assert` (your own invariant) or `ensure` (must hold in every build). One condition per assert, no calls that change state inside one, never to guard an environment failure.
- Give every loop a visible bound. Use a loop with an explicit stack instead of recursion.
- Free a local allocation with a `defer` next to it, return it, or store it where its owner frees it.
- Add `#assert(size_of(T) == N)` for packed structs.
- Write names out: `buffer` not `buf`, `message` not `msg`. Put `max`, `min` and `total` at the end (`latency_ms_max`).
- No `using`, `transmute`, `auto_cast`, `fallthrough`, `#no_bounds_check` or block comments.
- No proc that only forwards its parameters, no field written from outside the type's own procs, no declarations that reference each other in a circle.
- Lines at most 100 columns, procedure bodies at most 70 counted lines, files at most 2000.
- `name-case`: types, enum members and parametric types are Ada_Case; constants, parametric values and package-level literal variables are SCREAMING_CASE; procedures, procedure groups, variables, parameters, results, fields, labels, loop variables, type-switch variables, import aliases and foreign import names are snake_case.
- C-ABI names must be snake_case, Ada_Case or SCREAMING_CASE. Keep the C symbol with `link_name` and rename the Odin side.
- The compiler also runs with `-vet-nil-deref -vet-uninitialized -vet-atomic-access`.
- `odx.json` may not set a test define that can hide a failure or a leak: `ODIN_TEST_NAMES`, `ODIN_TEST_TRACK_MEMORY` other than `true`, `ODIN_TEST_INLINE` other than `false`, or `ODIN_TEST_LOG_LEVEL=fatal`.
- odx checks only darwin_arm64 and linux_amd64. Code for other targets is not checked.

## Run it
- Put the project's pinned compiler on PATH first (`mise.toml`, `odx.json` "odin").
- Format changed files with the `odinfmt` bundled beside `odx` from `github:RATIU5/odx`: `odinfmt -w <dir>`. `odx init` writes `odx.json` and `odinfmt.json` (4 spaces, no tabs).
- After changes, run `odx check --summary-line --max-findings 20`. Report its exit code and the pending count. odx never replaces `odin check`.
- `odx test` runs the tests under a memory tracker. It executes code, so it belongs to testing, not to writing code.
- `odx run [DIR] -- ARGS` runs the program under the tracker. With `--json` or `--sarif`, the program's stdout goes to stderr so stdout stays the report.
- `--sarif` prints SARIF 2.1.0. `--summary-line` adds a last stdout line `odx-summary key=value ...`. Neither combines with `--json`, and `--sarif` also rejects `--summary-line` and `--max-findings`.
- Exit 0 is no findings, 1 is findings, 2 is an error, and a signal N that stops odx gives 128+N. On exit 2 report the error code (config, compiler mismatch, or an unpinned mise shim; for example `compiler-mismatch` or `config-invalid`) and fall back to `odin check`; do not skip odx silently, and never retry in a loop.

## pending
- Packages under `pending` in `odx.json` are held back, and `odx check` exits 0 with them unchecked. `odx init` lists every failing package there.
- Always report the pending count beside the exit code. `odx check --pending` also prints the held-back findings.
- Never add a `pending` entry or change `odx.json` without asking. When a package has nothing left to fix, `pending-stale` asks for its removal: ask first.

## Ignores
- Ignores are `// odx:ignore <rules> <reason>` or `// odx:ignore-file <reason>`. Every rule is ignorable except `odin`, `ignore-invalid`, `ignore-unused` and `pending-stale`.
- The guard blocks new `odx:ignore` and `odx:ignore-file` comments. If code cannot meet a rule, stop and give the user the rule, the line and the reason.
