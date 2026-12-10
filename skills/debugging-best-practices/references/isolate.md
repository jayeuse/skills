# Reproducing and narrowing

## Build the signal

Take the highest row in this table that can reach the bug.

| Signal | Use for |
|---|---|
| A failing test at the level where it happens | Most logic bugs |
| `curl` or a small script against the running app | API behavior |
| A browser script (Playwright) that checks the page, console, or network | Only visible in the UI |
| Saved real input (request body, file, event) replayed | "Only with that data" |
| A small harness that calls one function with fakes around it | Deep logic, slow setup |
| The same input through old and new versions, outputs compared | Changed behavior without an error |
| Many random inputs in a loop | Wrong only for some inputs |

Make it **fast** (seconds), **specific** (checks this symptom, not "did not crash"), and **repeatable** (fixed time, seed, data).

## Find the layer

In a system with several parts, check what goes in and comes out at each boundary once, then go into the one where it turns wrong. Browser request, API log, service, SQL, row.

   Wrong: rewrite the React component because the list looks wrong
   Correct: the network tab shows the API already returns duplicates, so look at the query

## Trace a bad value back

1. Find the line that failed.
2. Ask who passed that value, and repeat, until the code that **made** it.
3. Ask whether that state is allowed. If yes, handle it where the code broke. If no, fix its maker; a check at the crash hides the bug.

Can't see the callers? Log the stack just before the failing operation (`traceback.print_stack()`, `new Error().stack`).

## Compare with something that works

Find similar code, another environment, or an older version that works. List **every** difference, then remove them one at a time.

## Regressions: bisect

1. `git status` must be clean. Set aside unfinished work in a named stash first, and restore it after.
2. Run:

```bash
git bisect start
git bisect bad                 # current commit fails
git bisect good <known-good>   # this one worked
git bisect run <script>        # exit 0 good, 1 bad, 125 cannot test
git bisect reset               # always, even if you stop early
```

3. Keep the test script outside the repository, so checkouts do not remove it.
4. Reinstall dependencies inside the script when lockfiles changed across the range.

## When you cannot reproduce

Say so. Then gather: exact time, user, version, input, and logs with that request ID. Add a targeted permanent log line that would answer the question next time. Do not ship a guess as a fix; if you ship a guard, call it a guard and say the cause is unknown.
