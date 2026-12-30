# r5-stack

My personal Claude Code plugins for various programming languages and tasks.

| Plugin    | What it does                                                                                       |
| --------- | -------------------------------------------------------------------------------------------------- |
| `r5-odin` | Odin rules, knowledge (including allocators, C mapping and FFI) and a comment guard. `r5-code` does the coding, `r5-test` the testing. |
| `r5-bootstrap` | A skill that audits a repo and sets up what is missing: README, CODEOWNERS, mise, Knope, cocogitto, GitHub Actions, plus a GitHub settings hand-off. |
| `r5-aim` | A project's foundation. `principles` keeps its decision rules, `goals` its success measures, and `vet` judges new ideas against both. A session hook points Claude at the files when they exist. |
| `r5-code` | General coding practices in any language: a `coding` skill and a `coder` agent that writes and builds code without comments and without running it. |
| `r5-test` | `test-commit` runs a project's tests against a commit in a temporary worktree and explains failures without editing code. |
| `r5-util` | Utility skills. `improve-context` audits and improves CLAUDE.md, AGENTS.md and other LLM context docs. `pr` creates or updates a draft PR. |

## Install

In Claude Code:

```
/plugin marketplace add RATIU5/r5-stack
/plugin install r5-odin@r5-stack
/plugin install r5-bootstrap@r5-stack
/plugin install r5-util@r5-stack
/plugin install r5-code@r5-stack
/plugin install r5-test@r5-stack
/plugin install r5-aim@r5-stack
```

Or from a shell:

```bash
claude plugin marketplace add RATIU5/r5-stack
claude plugin install r5-odin@r5-stack
claude plugin install r5-bootstrap@r5-stack
claude plugin install r5-util@r5-stack
claude plugin install r5-code@r5-stack
claude plugin install r5-test@r5-stack
claude plugin install r5-aim@r5-stack
```

### Requirements

- Claude Code with plugin support.
- `python3` on PATH for the hooks and scripts.
- Odin on PATH for the checks the rules ask for. The baseline is Odin dev-2026-12. odx 0.6.0 (rule set 4) and `odinfmt` are used when a project has `odx.json`. Examples in the plugin were checked on 64-bit macOS. Linux and Windows were not run.

## Layout

```
.claude-plugin/marketplace.json
CHANGELOG.md
LICENSE
README.md
plugins/r5-odin/             Odin plugin
plugins/r5-bootstrap/        repo bootstrap plugin
plugins/r5-util/             utility skills plugin
plugins/r5-code/             general coding plugin
plugins/r5-test/             commit testing plugin
plugins/r5-aim/              principles, goals and vetting plugin
tests/r5-odin/               hook tests, the allocator test suite, and evals
tests/r5-odin/evals/         eval tasks, graders, and run scripts
tests/r5-bootstrap/          skill checks and an end-to-end tool test
tests/r5-test/               test runner checks
tests/r5-util/               PR gather script checks
tests/r5-aim/                hook test, and skill eval and trigger cases (no runner)
```

Run the tests from the repo root:

```bash
python3 -I tests/r5-odin/test_hooks.py
python3 -I tests/r5-odin/test_manifest.py
python3 -I tests/r5-odin/test_odx_contract.py
odin test tests/r5-odin/allocators -vet -strict-style
python3 -I tests/r5-bootstrap/test_skill.py
python3 -I tests/r5-test/test_run.py
python3 -I tests/r5-util/test_pr_gather.py
python3 -I tests/r5-aim/test_hook.py
claude plugin validate .
```

r5-bootstrap end-to-end (needs mise and network):

```bash
bash tests/r5-bootstrap/e2e.sh
```

An opt-in end-to-end check runs real `claude -p` sessions and makes API calls:

```bash
tests/r5-odin/e2e.sh
```

A small eval set compares Odin tasks with and without the plugin. Each task has a prompt, a stub, a reference solution and a grader that runs `odin test`. A second result says whether `odx check` is clean, so the eval set also needs odx 0.6.0 and `odinfmt` on PATH. The self-check needs no API calls. The run does:

```bash
python3 -I tests/r5-odin/evals/test_measure.py
tests/r5-odin/evals/selfcheck.sh
tests/r5-odin/evals/run.sh with 3
tests/r5-odin/evals/run.sh without 3
tests/r5-odin/evals/run.sh none 3
```

Modes: `with` loads the plugin, `without` is your normal setup, and `none` also blocks a user skill named `odin`. `measure.py` runs a built program with a time limit and a memory cap and reports peak memory.

## License

MIT. See `LICENSE`.
