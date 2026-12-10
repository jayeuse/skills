# Async

1. Use async for many concurrent waits. A simple script stays synchronous.
2. Never block the event loop: no `time.sleep`, sync HTTP, or sync database call inside `async def`. Move unavoidable blocking work to `asyncio.to_thread`.
3. Run related tasks in an `asyncio.TaskGroup`, so one failure cancels the rest.
4. Keep a reference to every task you create, or it can disappear mid-run.
5. Bound concurrency (a semaphore) when starting many requests.
6. Use `asyncio.timeout` for deadlines.
7. Do not swallow `CancelledError`.

   Wrong: `for url in urls: asyncio.create_task(fetch(url))`
   Correct: `async with asyncio.TaskGroup() as group: tasks = [group.create_task(fetch(url)) for url in urls]`
