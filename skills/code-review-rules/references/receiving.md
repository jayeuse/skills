# Handling review feedback

## Before changing anything

1. Read all of it.
2. If an item is unclear, ask before implementing **any** related item. Half-understood feedback gives wrong fixes.
3. Check each item against the code: is it true here? Would the suggestion break something, contradict a decision the user made, or add something nobody uses (search for callers)?

## Decide each item

| Item is | Do |
|---|---|
| True and blocking | Fix it, with a test that fails first |
| True, minor, cheap | Fix it |
| True but rare, or needs real complexity | Record one line as a known item |
| Wrong | Say why, with code, a test, or output |
| Outside this change | Note it; do not widen the change |
| A matter of design or scope | Ask the user; do not settle it yourself |

The user's own comments are instructions once understood. Still say if one would break something.

## Fix

1. Blocking and security first, then the simple ones.
2. One item at a time, with its focused test.
3. A fix is proven by its failing-first test and CI. Do not start another review round, except for a security fix.
4. If the reviewer could not understand the code, make the code clearer; do not only explain in the reply.

## Reply

Answer every item: fixed (what changed), declined (why), known item, or question. No praise and no apology; state facts. If you pushed back and were wrong, say what you checked and fix it. Post to an outside system (such as a pull request thread) only when asked.

   Wrong: "Great catch! I'll fix all of these right away."
   Correct: "1 fixed in note.py:41, test added. 2 declined: `limit` is capped by PageQuery (page.py:9). 3: do you want soft delete? It changes the API."
