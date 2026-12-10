# Asking for a review

## Whether and when

1. One review per part of the work, when it is complete and its fast checks pass, not per small edit.
2. A security review only when a protected control or untrusted input changes.
3. Do small, tightly connected work without a separate reviewer; read your own diff once.
4. Use an independent reviewer (fresh context, ideally another model) when a mistake would be costly.

## Prepare the change

1. One purpose. Keep refactoring in its own commit or change.
2. Read your own diff first. Remove debug output and unrelated edits.
3. Describe: what changed, why, how you verified it, what you did not verify, where to look first.

## The brief

A reviewer starts with nothing. Give:

| Item | Content |
|---|---|
| Contract | Outcome, what must stay the same, exclusions, criteria with IDs |
| Scope | Base and head commits, and any uncommitted files |
| Pointers | Spec or issue path, the project's `AGENTS.md`, relevant skills including this one |
| Limits | Read-only; no edits, no broad test suites, no deploys |
| Return | Verdict per criterion, findings tagged and evidenced, what was not checked |
| Stop | When every changed line is covered; no second round |

Do not give your session history, your opinion that it is correct, or a list of what you think is fine. It steers the reviewer away from your blind spots.

   Wrong: "I refactored auth, it works, please confirm."
   Correct: "Review `abc123..def456` against criteria AC-1..AC-3. Read-only. Report BLOCKING or NON-BLOCKING with file:line and a trigger."

## When the report returns

The report is a claim, not proof. Check each `BLOCKING` finding against the code before acting, and confirm the reviewer did not edit anything (`git status`). Then follow `receiving.md`.
