# Schema design

1. Normalize first. Denormalize only for a measured read problem, and say what keeps the copy correct.
2. Give every table a primary key.
3. Put rules in constraints: `NOT NULL`, `UNIQUE`, `CHECK`, foreign keys. Application checks lose races.
4. Choose `ON DELETE` on purpose for each foreign key.
5. Use real types for dates, numbers, and booleans. Do not store them as text.
6. For a set of values that changes with the business, use a lookup table or `CHECK`, not a native enum.
7. Use a JSON column only for optional or variable attributes. Promote a field to a column when you filter, join, or constrain on it.
8. Model many-to-many with a junction table, not a list in one column.
9. For multi-tenant data, put `tenant_id` on each tenant table, include it in unique constraints and indexes, and enforce it in queries or row security.
10. If rows are soft-deleted, every query and unique constraint must account for it (a partial unique index where the engine has one).
11. Partition only for a measured size or retention need, and decide early: adding it later rewrites the table.

## Primary keys

Use UUIDv7 for every new table. It is time-ordered, so inserts stay close together in the index, and any application instance can create it.

1. Generate it with the database function or the application's standard library. Check what a framework's UUID helper produces: some produce v4.
2. Store it in the native UUID type, or 16 bytes where there is none.
3. Do not use it as proof of access. It also reveals the creation time, so keep it out of places where that matters.
4. Do not convert existing keys unasked.

   Wrong: `tags TEXT -- "red,blue"`
   Correct: a `tag` table and a junction table
