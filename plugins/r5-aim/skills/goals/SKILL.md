---
name: goals
description: Define or judge measurable success criteria in docs/GOALS.md, for when a project or subsystem starts, "good enough" has no answer, something is about to be optimized, or a change needs a number to be judged against.
---

# Goals

Every goal has a metric, baseline, target and guardrail, plus the exact command, query or dashboard that produces the number. A goal missing one is not ready to judge work by.

## Define
1. Start from the user outcome. "Restore in under 5 seconds" is a goal, "use Redis" is a decision.
2. Write 3 to 5 project goals from `templates/GOALS.md`, highest priority first. Each subsystem goal traces up to one of them.
3. Prefer metrics an agent can check itself.
4. Measure the baseline before setting a target. An unmeasured one is written as `unmeasured`.
5. Give each target a date or milestone, or label it a standard. "None" is not a guardrail.
6. The user approves project goals. Tune subsystem targets inside them and log the change.

## Judge
1. Before a change, say which `G<n>` it serves, or that it serves none.
2. After it, run the goal's method and report before and after, guardrail included: `G2 8.1s -> 3.4s, success 99.2% -> 99.3%`.
3. A broken guardrail means not done. Put the tradeoff to the user, using `docs/PRINCIPLES.md` when it exists.
4. When `r5-test:test-commit` is installed, use it to measure committed revisions.

## Maintain
- IDs `G<n>` never change and are never reused.
- Move met goals to "Met goals" with the date and final number. Never delete them.
