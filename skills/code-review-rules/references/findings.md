# Verifying and reporting findings

## Verify each candidate

1. Can that state really happen? Follow the input from where it enters. A guard upstream or a type that forbids it kills the finding.
2. Is the result really unwanted? A choice the spec made is not a defect.
3. Is it from this change? Compare with the base. Old defects are listed apart.
4. Can you show it cheaply? A focused test or small script beats an argument. Put it outside the repository, and confirm the checkout matches the reviewed commit.

Judge each finding on its own. Dropping one because it resembles a false one lets a real defect through.

## Tag it

| Case | Tag |
|---|---|
| Wrong result, lost or corrupted data, security exposure, a broken flow, an unmet criterion | `BLOCKING` |
| Real, but users rarely see it and fixing adds complexity | Drop it, or one line under known items |
| Naming, structure, small cleanup, an idea | `NON-BLOCKING` |
| Cannot decide with the code available | `UNRESOLVED`, with what would settle it |

Severity follows impact, not how sure you feel or how hard the fix is. Never raise a tag to get attention.

## Write it

One finding per cause. If three lines show the same mistake, report it once and list the places.

```
[BLOCKING] web/src/features/notes/note-form.tsx:48
Field errors from a 422 are discarded.
Trigger: a title over 200 characters → the form shows nothing and keeps the old note.
Evidence: onError ignores error.fields; no test submits an invalid title.
Fix: pass error.fields to the inputs.
```

   Wrong: "This might cause issues with error handling in some cases."
   Correct: the block above

## Report shape

1. One line: can it merge? (`No blocking findings` or the count.)
2. `BLOCKING` findings, worst first.
3. `NON-BLOCKING`, one line each. Few; if there are many small ones, name the pattern once.
4. Criteria table: id, verdict, evidence.
5. Known items: real but rare, one line each.
6. Not from this change.
7. Not checked or not run.

A change fails only for `BLOCKING` findings or a `BLOCKING FAIL` criterion. A reviewer's praise or concern without a location and effect is not part of the report.
