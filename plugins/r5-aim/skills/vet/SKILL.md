---
name: vet
description: Judge a proposed feature, approach or claim against the project's principles and goals using the cheapest check that could prove it wrong, for when the user asks whether to build something or a change would be expensive or hard to undo.
---

# Vet

Read `docs/PRINCIPLES.md` and `docs/GOALS.md` first. Without them, report facts, say no verdict is possible, and offer `r5-aim:principles` or `r5-aim:goals`.

## Check
1. Restate the ask as a falsifiable claim with goal, amount, guardrail and principles.
2. A clear principle violation ends here. No experiment.
3. Before running anything, state what result means adopt, adapt or reject.
4. Use the lowest step that can tell the difference:
   1. Look it up in docs, prior art, logs or existing data.
   2. Measure the current system.
   3. Spike the riskiest assumption in a scratch directory, with a time limit.
   4. Compare offline on a fixed dataset.
   5. Try it on a slice of real use, only with the user's approval.
5. Spike code is thrown away. Measuring runs code, so run it in the main session, not through a build-only coding agent.

## Verdict
Lead with exactly one word, then the evidence and how to reproduce it, citing `P<n>` and `G<n>`.
- **Adopt.** Say the expected movement and how to verify it after shipping.
- **Adapt.** Say the change and the evidence that forced it.
- **Reject.** Say the fact that killed it.
- **Ask.** Only for a judgment call no measurement can settle. Ask that one question.

## Record
For an expensive or hard-to-reverse ask, save `templates/research-note.md` as `docs/research/YYYY-MM-DD-<slug>.md`. Otherwise the reply is enough. Evidence against a principle or goal is a proposed amendment, never a direct edit.
