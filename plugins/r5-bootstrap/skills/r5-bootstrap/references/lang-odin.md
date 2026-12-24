# Odin

Installed by mise: `mise use --pin odin`. In an `odx` project also pin `"github:RATIU5/odx"`: that release ships the matching `odinfmt` (built from OLS `dd0f85d`) beside `odx`, so do not install floating `ols` just for `odinfmt`. Add `ols` only when the project wants the language server, or in a project without `odx` that needs `odinfmt`. The archive is one folder (`odin`, `base/`, `core/`, `vendor/`); never move only the binary. Linking needs a system clang on the runner: add a `clang --version` step before the first step that links: `mise run test` in `ci.yml` and `mise run build` in `release.yml`.

## odx and odinfmt
- An `odx` project pins `odin` to the compiler named in `odx.json`. For odx 0.6.0: `odin = "dev-2026-12"` and `"github:RATIU5/odx" = "0.6.0"`. Releases exist for macOS arm64 and Linux amd64 (glibc 2.34 or newer). If the odx repository is private, mise needs `MISE_GITHUB_TOKEN` with read access.
- `odx init` writes `odx.json` and `odinfmt.json`; it needs the pinned `odin` on PATH and writes nothing when `odx.json` exists. When `odx.json` already exists, or `odx init` cannot run, copy `templates/odinfmt.json`, which is byte-identical to what `odx init` writes (4 spaces, `tabs: false`, width 100). Replace an existing `odinfmt.json` that differs only after asking. `odx check` ignores the repo's `odinfmt.json` and compares against that fixed config, so a different file makes `odinfmt` and `odx check` disagree. Keep `odinfmt.json` only at the repo root: a nested one overrides it for `odinfmt`.
- `odx --version` exiting 0 only means the binary runs, not that `odx check` succeeds. `odx test` and `odx run` need odx 0.6.0 or newer (rule set 4). Exit 2 is an error, not a finding: read the `odx: error: <code>` line on stderr. `compiler-mismatch` or `compiler-unsupported` means the `odin` on PATH is not the pinned one; `config-invalid` means `odx.json` is invalid or the root was not found.
- Run `odx check` only when the project root has `odx.json`. Otherwise never run or mention odx.

## Version
- One `VERSION` file per component, plain `x.y.z`. Create it with `1.0.0` when absent. Knope reads it with `{ path = "VERSION", regex = '(?<version>\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?)' }`.
- Embed it with `VERSION :: #load("../VERSION", string)` in the main package, using the relative path from that package's folder. No generated file.

## Tasks
- `build`: `odin build <pkg> -out:dist/<name> -vet -strict-style`.
- `test`: `odin test <pkg> -vet -strict-style`. In an `odx` project, `odx test` runs the tests under a memory tracker.
- `lint`: `odin check <pkg> -vet -vet-cast -strict-style -vet-nil-deref -vet-uninitialized -vet-atomic-access`. In an `odx` project also run `odx check`.
- `fmt`: `odinfmt -w -config:odinfmt.json <pkg>`, from the repo root.
- `fmt:check`: `odinfmt` has no check mode, and without `-w` it prints to stdout and exits 0, so compare each file with the formatter's output. `odinfmt --help` and `odinfmt --check` fail with `Missing_Flag`; `odinfmt -h` prints usage. From the repo root:
```
git ls-files -z -- '*.odin' ':!vendor/**' | while IFS= read -r -d '' f; do
  if ! odinfmt -stdin -config:odinfmt.json < "$f" | cmp -s - "$f"; then
    printf 'unformatted: %s\n' "$f" >&2
    exit 1
  fi
done
```
  It exits 0 when every tracked `.odin` file outside `vendor/` is formatted, and 1 when one differs or cannot be parsed. A missing `odinfmt.json` makes `odinfmt` fall back to tabs, so a 4-space file then fails. Put it in a script when it goes in `mise.toml` (`SKILL.md` Rules).
- Reuse the project's own flags when it already has them.

## .gitignore allowlist
Add anchored lines: `!/VERSION`, `!/**/*.odin`, `!/odinfmt.json`, `!/odx.json`, `!/ols.json`, and `!/vendor/**` when vendored.

## Dependencies
Vendor under `vendor/<name>/` or use a git submodule pinned to a commit.
