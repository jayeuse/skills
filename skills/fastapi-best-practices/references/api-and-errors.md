# API and errors

Canonical code in `assets/starter/app/`: `routers/note.py`, `errors.py`, `middleware.py`, `log.py`, `main.py`.

## Routes

1. Use `Annotated` dependencies, one function per HTTP operation, and no `...` defaults.
2. Set `response_model` to a public model. The return annotation is what the function really returns.
3. Status codes: 201 create, 204 delete, 401, 403, 404, 409, 422, 429.
4. Import the service module as `note_service`, because route and service functions share names.

## Errors and logging

1. Raise `AppError` subclasses from services. Add a subclass for a new status (429, 503); do not build error bodies in routes.
2. Keep `RequestValidationError` output free of `input` and `ctx`.
3. Log through loggers under `app`, so `RequestIDFilter` attaches the request ID.
4. Use pure ASGI middleware, not `BaseHTTPMiddleware`.
5. Keep an existing project's error shape.

   Wrong: `raise HTTPException(500, detail=str(exc))`
   Correct: `raise ConflictError("A note with this title already exists.")`

## Security

1. List CORS origins explicitly. Never combine `*` with credentials. The starter allows none.
2. Rate-limit login, registration, and password reset more strictly.
3. Never format user input into SQL.
4. Set security headers, body size limits, and HTTPS at the proxy or in ASGI middleware.
5. Disable interactive docs when the API is not public.
