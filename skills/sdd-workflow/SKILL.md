---
name: sdd-workflow
description: "Agree what to build before building it: outcome, what stays, exclusions, and testable criteria. Use at the start of any feature, fix, refactor, or design decision. Requires reading the matching reference files before acting."
metadata:
  sources:
    - "addyosmani/agent-skills spec-driven-development (MIT)"
    - "github/spec-kit templates (MIT)"
    - "obra/superpowers writing-plans (MIT)"
---

# SDD Workflow

Set the contract before implementation, and scale the effort to the uncertainty. The latest user message, `AGENTS.md`, and a project's own `sdd-workflow` win.

## STOP: read the references first

Before your first edit, command, or answer about the task:

1. Find **every** row below that matches.
2. Open each of those files now, in full. What you remember about the topic does not count.
3. Write `References read: <files>` before your first change.
4. If a file cannot be opened, stop and say so. If no row matches, this page is enough.

| If the task involves | Read |
|---|---|
| Several sessions or agents, several contracts, or a costly decision | `references/spec-file.md` |
| Writing a spec file, or handing work to another agent | `references/spec-file.md` |

   Wrong: write a handoff from memory
   Correct: `References read: spec-file.md`, then write it

## When to use

**Use when:** starting a feature, bug fix, refactor, behavior change, or design decision.

**Do not use when:** the work is only documentation or formatting.

## Project conventions

None. This skill works in any project. The project's `AGENTS.md` and code take priority over it.

## Owns / Does not own

| Owns | Does not own (owner) |
|---|---|
| Outcome, exclusions, acceptance criteria | Which tests and red-green order (testing workflow) |
| Decisions, slices, handoff | Framework, language, and schema rules (their skills) |
| | Data gathering and idea filtering (research workflow) |

## Skill instructions

### Conventions

| Size of work | Write |
|---|---|
| Small, clear, reversible (a bug with a known result) | One line: the expected result |
| A normal change | The contract below, in chat or the plan |
| Matches a row in the table at the top | A spec file |

```text
Outcome:     what the user can do afterwards
Keep:        behavior that must not change
Not doing:   what is out of scope
AC-1:        given <state>, when <action>, then <result>
Assumptions: what you did not verify
```

### Rules that always apply

1. Write criteria someone can observe, with real values. Turn "faster" into a number, or ask.
2. Add denial, invalid input, failure, concurrency, or recovery criteria only where this change exposes them.
3. Decide only what implementation needs. Do not invent fields, options, or targets.
4. Ask only if the answer changes outcome, safety, data, or permission, and give your recommendation. Otherwise state the assumption and continue.
5. Never weaken a criterion to fit the code. New ideas go under "Not doing".
6. A spec never authorizes deployment, destructive actions, or outside messages.

   Wrong: `AC-1: export works correctly`
   Correct: `AC-1: given 2 notes of mine and 1 of another user, when I export, then the file has my 2 rows only`

### Procedure

1. Read the affected code and tests. Separate what is current from what is proposed or assumed.
2. Size the work and write the contract.
3. Slice by the smallest piece that works end to end, and name the proof for each criterion.
4. Planning only: deliver and stop. Authorized work: continue without extra approval steps.
5. If a finding changes the scope, settle it before dependent edits.
6. Report each criterion at the end.

## Checklist

- [ ] `References read:` names every matching file, if any row matched.
- [ ] Outcome, preserved behavior, and exclusions are stated.
- [ ] Each criterion is observable and has a proof.
- [ ] Assumptions are marked as assumptions.
- [ ] Each criterion is reported as verified (with evidence), not verified, or changed (with the reason).
