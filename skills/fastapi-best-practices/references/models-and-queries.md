# Models and queries

Canonical code in `assets/starter/app/`: `models/base.py`, `models/note.py`, `models/page.py`, `services/note.py`, `database.py`.

## Models

1. Add every table model to `models/__init__.py`, or Alembic and tests will not see it.
2. In `XUpdate`, reject explicit `null` for columns that cannot be null (see `NoteUpdate`).
3. Rely on database constraints for uniqueness. Catch `IntegrityError` at the commit, roll back, raise `ConflictError`.
4. `EmailStr` needs the `email-validator` package.

## Queries and pagination

1. Use `.all()`, `.first()`, `.one()`, or `.one_or_none()` after `session.exec()`.
2. Wrap columns in `col()` for `.desc()` and operators that mypy rejects.
3. Apply the same filter to the page query and the count query.
4. Order by a unique column last. Rows with equal `created_at` can otherwise repeat or disappear between pages.
5. Use offset pagination. Change to a cursor only for large or fast-growing tables where offset is measurably slow, and agree the response shape first.

   Wrong: `.order_by(Note.created_at)`
   Correct: `.order_by(col(Note.created_at).desc(), col(Note.id))`

## Relationships

```python
class Team(TableBase, table=True):
    heroes: list["Hero"] = Relationship(back_populates="team", cascade_delete=True)


class Hero(TableBase, table=True):
    team_id: uuid.UUID | None = Field(default=None, foreign_key="team.id", ondelete="CASCADE")
    team: Team | None = Relationship(back_populates="heroes")
```

1. Set `back_populates` on both sides.
2. Use `link_model=` for many-to-many. If the link has extra fields, work with the link objects.
3. Pair `cascade_delete=True` with `ondelete=`. `ondelete="SET NULL"` needs a nullable key.
4. When files are split, use `TYPE_CHECKING` imports and string annotations.
5. Avoid N+1 queries: `selectinload()` for collections, `joinedload()` for many-to-one.
6. Return one level only.

   Wrong: `TeamPublic.heroes: list[Hero]` (table model, leaks every column)
   Correct: `TeamPublicWithHeroes.heroes: list[HeroPublic]`, where `HeroPublic` has no `team`

## Datetimes

SQLModel maps `datetime` to `UTCDateTime`: it stores UTC and returns aware UTC, also on SQLite.

1. Pass aware values in writes and filters. Naive parameters fail at execution.
2. Do not add `DateTime(timezone=True)`. It bypasses the UTC handling.
3. Use `AwareDatetime` on input models that must reject naive values.
4. Use `NaiveDatetime` only for intentional naive storage.

   Wrong: `Field(sa_column=Column(DateTime(timezone=True)))`
   Correct: a plain `datetime` field, with `Field(default_factory=utc_now)` from `models/base.py`

## Migrations

1. Run `alembic revision --autogenerate -m "..."`, then read the file. A rename appears as drop and add, which loses data.
2. Never call `create_all()` outside tests.
3. A model change does not convert existing data. Read SQLModel's datetime migration guide before upgrading an old database.
