---
name: tdd-workflow
description: "Test first for any behavior change, bug fix, or refactor, in any language: which tests to write, red then green, and what to run. Use before changing behavior or tests. Requires reading the matching reference files before acting."
metadata:
  sources:
    - "obra/superpowers test-driven-development (MIT)"
    - "mattpocock/skills tdd (MIT)"
    - "addyosmani/agent-skills test-driven-development (MIT)"
    - "TDAD, arXiv 2603.17973"
---

# TDD Workflow

Write the fewest tests that catch real breaks, and see each fail before it passes. `AGENTS.md` and a project's own `tdd-workflow` win.

## STOP: read the references first

Before your first edit, command, or answer about the task:

1. Find **every** row below that matches.
2. Open each of those files now, in full. What you remember about the topic does not count.
3. Write `References read: <files>` before your first change.
4. If a file cannot be opened, stop and say so. If no row matches, this page is enough.

| If the task involves | Read |
|---|---|
| A database, auth, UI, async, or time | `references/test-design.md` |
| A flaky test, or merging or removing tests | `references/test-design.md` |

   Wrong: pick the test layer for a permission rule from memory
   Correct: `References read: test-design.md`, then pick it

## When to use

**Use when:** adding or changing behavior, fixing a bug, refactoring, or editing tests.

**Do not use when:** the change is documentation, formatting, generated files, configuration wiring, pure styling (check it in a browser), or a throwaway spike. If a pre-test is impractical (some migrations), say why and how it was checked.

## Project conventions

None. This skill works in any project. The project's `AGENTS.md` and code take priority over it.

## Owns / Does not own

| Owns | Does not own (owner) |
|---|---|
| Which tests, red-green order, what to run | Contract and criteria (spec workflow) |
| Test quality | Test tools and syntax (language and framework skills) |
| | Finding a bug's cause (debugging skill), reviewing a change (code review skill) |

## Skill instructions

### Conventions

| Topic | Convention |
|---|---|
| Ownership | One test owns each behavior |
| Layer | The lowest one that can really fail |
| Assertions | The outcome at a public boundary (response, screen, stored row) |
| Expected values | Literal |
| Fakes | Only what you cannot run or control |

### Rules that always apply

1. **Name the break:** the realistic defect this test catches. No break, no test.
2. Extend the existing test for a behavior before adding another.
3. Never fake the thing under test.
4. Stop and report if a test contradicts the contract, cannot pass honestly, or the code behaves differently from the plan.
5. Never special-case code, or weaken, skip, or delete a test, to get green.
6. Do not rerun a command when nothing changed.
7. Run the tests of the changed code and of every module that reads it (search the callers' tests). A shared layout or UI change also runs the project's cross-page budget and performance tests.
8. Before a push that moves code or changes a shared response shape, search the whole test tree for patch targets, fakes, literal key sets, and expected totals.
9. A delegate runs only the red-first run of its new tests. The parent runs one build and one combined batch per work unit. Never ask a delegate for a whole-directory batch.

   Wrong: `if user_id == "test-user": return forbidden()`
   Correct: implement the permission rule, or say the expected value is wrong

### Procedure

1. Find the project's test command, search for tests that use what you will change, and run them. Note what already fails.
2. Write one test for one behavior. See it fail for the intended reason. An import, syntax, or setup error is not a red.
3. Write the least code that passes. It must also work for inputs the test does not use.
4. Clean up while green, then run the tests from step 1 again.
5. Repeat. Do not write all the tests first.

Near the end of the work, run a release smoke pass.

For a bug, reproduce the exact failing input before fixing. For a refactor, protect current behavior first, and do not invent a failure.

## Checklist

- [ ] `References read:` names every matching file, if any row matched.
- [ ] Each new test names its break and was seen failing, then passing.
- [ ] The tests from step 1 pass.
- [ ] No test was weakened, skipped, or special-cased.
- [ ] Commands and results are reported, or the gap is named.
