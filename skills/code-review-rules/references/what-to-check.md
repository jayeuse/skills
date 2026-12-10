# What to check

In this order. Stop and report early when the design itself is wrong; line comments on code that must be rewritten waste both sides.

## 1. Intent and design

1. Does it do what was asked, all of it, and nothing extra?
2. Does it belong here and follow the project's existing pattern?
3. Is there already a helper or component that does this?

## 2. Behavior

1. Trace the main path and each failure path with realistic input.
2. When one member of a fixed set changes (status, role, type), check what happens to the others.
3. Read-then-write by two users at once: is there a constraint or lock?
4. For each changed function or shape, find its callers and consumers. Do they still work?

## 3. Removed code

For each deleted or replaced block: what did it guarantee, and who guarantees it now? Removed checks, filters, and tests need a stated reason. `git log -S "<removed text>"` shows why it was added.

## 4. Security (when a protected control or untrusted input changed)

| Look for | Example |
|---|---|
| Access without an owner or role check | Fetch by id alone |
| Input reaching a query, command, path, or HTML | f-string SQL, `dangerouslySetInnerHTML` |
| Secrets or personal data in code, logs, errors, client bundle | Token logged, key in `NEXT_PUBLIC_` |
| State change without CSRF protection under cookie sessions | |
| Unbounded work from a user | No page limit, no body limit |
| New or upgraded dependency | Needed? Maintained? Lockfile diff sensible? |

## 5. Data

1. Does the migration work on existing rows, and with the old code still running?
2. Is anything dropped, renamed, or rewritten that cannot be restored?
3. Does a new query have an index, and one commit per use case?

## 6. Errors

1. Empty or broad `except`/`catch`, or "log and continue" that hides a failure.
2. A default value or fallback that makes wrong data look valid.
3. Does the user learn that it failed?

## 7. Tests

1. Would a test fail if this change were broken? Name the break: inverted condition, dropped filter, old status code.
2. If unsure and you may write, try it: break the line, run the focused test, restore the file. In a read-only review, name the break and the missing assertion instead.
3. A test that mocks the thing under test, only checks "no error", or compares a snapshot does not count.
4. Weakened or deleted tests are findings unless the behavior changed on purpose.

## 8. Simplicity

Flag only what will cause trouble, and name the trouble: speculative options or layers, a second source of truth, duplicated logic that will drift, feature logic placed in shared code. Style preference is not a finding.

## 9. Around the code

New environment variable, port, script, or migration step: documented, in `.env.example`, and handled at deploy? API changes: old browser tabs still work?

## UI changes

Loading, empty, and error states; keyboard use; narrow screen. Reading code cannot confirm how it looks; say if you did not see it.

   Wrong: review only the added lines
   Correct: the diff removes `.where(Note.owner_id == user.id)`; check who else relied on it
