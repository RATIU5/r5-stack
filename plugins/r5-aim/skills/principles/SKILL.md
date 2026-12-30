---
name: principles
description: Create, apply or amend the ranked decision rules in docs/PRINCIPLES.md, for when a tradeoff has two defensible answers, the same decision keeps recurring, a large architecture change is starting, or the user asks for project principles.
---

# Principles

A principle picks a side, such as "When X conflicts with Y, choose X, because Z." One that rules nothing out gets sharpened or deleted.

## Apply
1. Read `docs/PRINCIPLES.md` before proposing options.
2. Pick the 1 to 3 principles that bear on the decision, and say the choice each pushes toward.
3. Where two conflict, the earlier one wins. Say that they conflict.
4. Where none applies, make the call and offer it as a candidate principle.
5. In the reply, cite by ID only the principles that changed a choice.

## Create
1. Read the README, recent commits and code shape for decisions already repeated.
2. Ask about tradeoffs with two defensible answers, never about values.
3. Draft 5 to 9 principles from `templates/PRINCIPLES.md`, highest priority first. For each, name a plausible proposal it rejects.
4. Write the file only after the user approves the draft.

## Amend
- Revise or retire a principle that stops deciding well. Never add a competing one.
- IDs `P<n>` never change and are never reused.
- Change the file only after the user approves, and add one changelog line with date, change and evidence.

Process rules such as "always write tests first" do not belong here.
