# Performance problems

Measure first. A guess about speed is usually wrong.

## Order

1. Define the complaint in numbers: which action, how long now, how long is acceptable, with what data size.
2. Measure a baseline, several runs, with realistic data.
3. Find where the time goes before you change anything.
4. Change one thing, measure the same way, and keep it only if it moved the number.

## Where the time goes

| Layer | Measure with |
|---|---|
| Browser | Network waterfall; performance panel; React profiler for re-renders |
| API | Time per request in logs; `py-spy` or `cProfile` for CPU |
| Database | Query count per request; `EXPLAIN (ANALYZE, BUFFERS)` |
| Tests and build | `pytest --durations=10`; the CI step timings |
| Host | `docker stats`, `free -h`, `df -h` |

## Usual causes

1. N+1 queries: one query per row.
2. A missing index, or loading all rows to show a page.
3. Waiting on a slow outside call with no timeout.
4. Work repeated on every request or render.
5. A pool or limit that is full, with the CPU idle.

   Wrong: add a cache because the page is slow
   Correct: count the queries (51 for 50 rows), load them together, measure again

## Report

"Before: 2.4 s (median of 10, 5,000 rows). After: 180 ms. Change: one joined query." Without numbers, say it is unmeasured.

For memory that only grows, record it over time under the same load, then compare heap snapshots or object counts between two points.
