# Types

1. Annotate every function's parameters and return.
2. Write `X | None`, `list[str]`, `class Box[T]`. Not `Optional`, `List`, or a module-level `TypeVar`.
3. Never write `Any`, including inside `dict[str, Any]`.
4. A source that returns `Any` (`json.loads`, untyped libraries) is annotated `object` at once. The checker does not catch an unannotated one.
5. Parse outside data into a typed object at the boundary (Pydantic, or a dataclass built after checks). Do not pass raw dicts around.
6. `object` is not for parameters or returns inside the program.
7. Use `Protocol` to accept anything with the needed methods.
8. Use `Enum` or `Literal` for a closed set, and `assert_never` to prove every case is handled.
9. Do not use a mutable default argument.

   Wrong: `data = json.loads(raw)` then `data["name"]`
   Correct: `body: object = json.loads(raw)` then `settings = Settings.model_validate(body)`
