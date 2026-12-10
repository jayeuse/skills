# Intermittent and flaky failures

A failure that happens sometimes is still a bug with a cause. Do not rerun until it passes.

## Raise the rate first

If you already have steps that fail every time, it is not random: use them and skip to "Name the kind".

You cannot debug a 1-in-100 failure; you can debug a 1-in-2.

```bash
for i in $(seq 50); do <focused test command> || { echo "failed on run $i"; break; }; done
```

Then add load, parallel runs, slow network, or a short sleep at the suspected gap (temporary) until it fails often.

## Name the kind

| Fails when | Suspect | Check |
|---|---|---|
| Run with other tests, passes alone | Shared state: database rows, globals, caches, mocks not reset | Run the test alone, then after each neighbor |
| Order changes | One test depends on another | Shuffle the order and note the seed |
| Machine is slow or busy | A fixed wait or timeout | Search for `sleep`, `setTimeout`, short timeouts |
| Near midnight, month end, or in CI | Time zone, clock, date math | Freeze the time; run with `TZ=UTC` and another zone |
| Two users or requests at once | Read-then-write without a lock or constraint | Run the two operations concurrently |
| First request after idle | Closed connections, cold start | Connection settings, keep-alive timeouts |
| After a while | Leak: connections, files, memory | Count them over time |

## Wait for the condition, not the clock

   Wrong: `await sleep(500); expect(list).toHaveLength(3)`
   Correct: `await waitFor(() => expect(list).toHaveLength(3))`

A fixed delay is right only when the delay is the behavior under test; say why in a comment. Every wait has a timeout with a message.

## Fixing a race

Make the bad interleaving impossible (a database constraint, a lock, one owner of the state), not less likely.

   Wrong: add `time.sleep(0.1)` before the insert
   Correct: a unique constraint, and handle the conflict

## Prove it

Run the loop that used to fail, many more times than it took to fail before. State the count: "failed 7 of 50 before, 0 of 200 after". If you only lowered the rate, say that.
