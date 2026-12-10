# Async (only when the project already uses it)

```python
# app/database_async.py
from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession

from app.config import settings

engine = create_async_engine(settings.database_url, pool_pre_ping=True)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session
```

1. Import `AsyncSession` from `sqlmodel.ext.asyncio.session`. Query with `await session.exec(...)`.
2. Await `get`, `commit`, `refresh`, and `delete`.
3. Eager-load each relationship that you touch. Lazy loading raises `MissingGreenlet`.
4. Do not mix sync and async sessions. Do not add async only "for performance".
5. Test with `httpx.AsyncClient(transport=ASGITransport(app=app))` and an async session override.

   Wrong: `from sqlalchemy.ext.asyncio import AsyncSession`, then `(await session.execute(q)).scalars().all()`
   Correct: `from sqlmodel.ext.asyncio.session import AsyncSession`, then `(await session.exec(q)).all()`
