# Search and specialized data

## Full-text search

1. Use the engine's feature before adding a search service: Postgres `tsvector` with GIN, MySQL `FULLTEXT`, SQLite FTS5.
2. For typos and substrings in Postgres, use `pg_trgm`.
3. Keep the search index updated in the same write, or state the delay.

   Wrong: `WHERE name LIKE '%term%'` on a large table with no suitable index
   Correct: a trigram or full-text index, confirmed by the plan

## Vector search

1. Use it for similarity of meaning, not for exact values. Combine with keyword search when names or codes matter.
2. Store the embedding model and version. Changing the model means embedding everything again.
3. Approximate indexes trade recall for speed. Measure recall on your data.
4. Apply tenant and permission filters, and check that filtered searches still return enough rows.

## JSON, geographic, files

1. Index the JSON paths you query. Promote stable fields to columns.
2. Use a spatial extension (PostGIS) for location queries.
3. Store large files in object storage, and keep their key, size, type, and checksum in the database.

## Specialized indexes

Use partial indexes for a frequent subset, expression indexes for computed filters, and GIN, GiST, or BRIN only where the data shape fits. Confirm each with the plan.

## Materialized views

1. Use one when a report is expensive and may be slightly stale.
2. State how and when it refreshes. Postgres does not refresh it automatically.
3. `REFRESH ... CONCURRENTLY` avoids blocking readers and needs a unique index.
4. It does not apply row security for its readers. Restrict access, or filter by tenant.
5. MySQL and SQLite have none: use a summary table and a refresh job.
