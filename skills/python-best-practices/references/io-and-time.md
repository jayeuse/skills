# Files, processes, and time

## Files

1. Use `pathlib.Path`, and give `encoding="utf-8"` for text.
2. A path built from input must stay inside its folder: resolve it, then check `is_relative_to`.
3. To replace an important file, write a temporary file beside it and rename it over.
4. Treat downloaded files and archives as untrusted.
5. In a CSV or spreadsheet export, a cell that starts with `=`, `+`, `-`, `@`, a tab, or a carriage return can run as a formula. Prefix text cells like that with `'`.

## Subprocesses

1. Pass a list of arguments. Do not use `shell=True` with any input.
2. Use `check=True` and a `timeout`.
3. Prefer a library over calling a command when one exists.

## Time

1. Use `datetime.now(UTC)`. Never `utcnow()` or a naive `now()`.
2. Store and compare in UTC; convert only for display.
3. A calendar date with no time is a `date`, not a midnight `datetime`.
4. Use `time.monotonic()` to measure how long something took.

## Secrets and settings

Read settings once into a typed object at startup, and fail immediately if one is missing.

   Wrong: `subprocess.run(f"convert {name} out.png", shell=True)`
   Correct: `subprocess.run(["convert", name, "out.png"], check=True, timeout=30)`
