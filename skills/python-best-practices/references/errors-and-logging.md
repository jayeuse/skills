# Errors and logging

## Errors

1. Check input before doing expensive or irreversible work.
2. Raise the specific exception, with what failed and which value. Never include a secret.
3. Chain with `raise ... from error`.
4. `except Exception` belongs only at the outermost boundary, where it logs with the traceback and fails the operation.
5. In a batch, record each failure and report them. Do not stop silently or pretend success.
6. Do not use `assert` for checks that must run in production.

## Retries

1. Set a timeout on every network call.
2. Retry only temporary failures (timeouts, 429, 503), a limited number of times, with growing delays and jitter.
3. Retry in one layer only.
4. Retry a write only if it is safe to run twice.

## Logging

1. `logger = logging.getLogger(__name__)` in each module. Configure logging once, at the entry point.
2. Pass values as arguments: `logger.info("Saved %s", item_id)`.
3. Use `logger.exception(...)` inside `except` to keep the traceback.
4. Do not use `print` for diagnostics. `print` is for a command's real output.
5. Never log secrets or personal data.

   Wrong: `except Exception: pass`
   Correct: `except TimeoutError as error: raise SyncError(account_id) from error`
