# Promises and errors

1. Every promise is awaited, returned, or explicitly marked with `void` where failure is already handled.
2. Run independent work with `Promise.all`; use `Promise.allSettled` when each result matters on its own.
3. Do not pass an `async` function to `forEach`. Use `for...of` or `Promise.all`.
4. Give network calls a timeout (`AbortSignal.timeout`).
5. Retry only temporary failures, a limited number of times, and never an unsafe write.
6. Throw `Error` subclasses with context, and keep the original with `{ cause }`.
7. A `catch` handles the error or rethrows it. It does not just log and continue as if it worked.
8. Expected failures are values (a result union); bugs are exceptions.

   Wrong: `items.forEach(async (item) => await save(item));`
   Correct: `await Promise.all(items.map((item) => save(item)));`
