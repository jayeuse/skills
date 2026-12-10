# Test design

## Layers

| Layer | Owns |
|---|---|
| Unit | Rules, transforms, parsers, state machines |
| Integration | Wiring, serialization, access control, component states |
| Real database | Queries, transactions, constraints, locks, grants, row security. Same engine as production |
| Browser | A few full journeys and one example per error class, never an input matrix |

A higher layer does not repeat a lower layer's cases.

## Quality

1. Same-branch inputs share one parameterized table. Parsers and round trips suit a property test.
2. No change detectors: constants, class names, markup, pixels, or call counts, unless a user depends on them.
3. A fake has the same shape as the real thing.
4. Deterministic: own the data, set time and randomness, no sleeps, no order dependence, no live services.
5. Build expensive fixtures once and copy them per test.
6. Name tests by behavior, not ticket numbers.
7. In UI tests, find elements by role, label, or text.

## Access control

Test success and denial directly. When the change is to auth wiring itself, use the real auth path with generated test keys, not a bypass.

## Flaky, merged, and removed tests

1. Find the cause. Do not retry until it passes.
2. Removing or merging tests is its own commit, with evidence that the behavior stays covered, for the human to review. Never inside a fix.

   Wrong: `sleep(2)` before checking a background job
   Correct: wait for the observable result, or run the job directly
