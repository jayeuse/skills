# Data movement and analytics

## Realtime

1. Notifications can be lost. Clients must reload state after reconnecting. Postgres `LISTEN/NOTIFY` is not durable.
2. Check authorization for each subscription, not only for queries.
3. Poll on an interval if that meets the need.

## Change data capture

1. To publish events reliably, write an outbox row in the same transaction, or read the change log with a CDC tool.
2. Consumers must handle duplicates and order.
3. A stopped consumer of a Postgres replication slot keeps WAL until the disk fills. Monitor and remove unused slots.
4. Plan for schema changes: they break consumers.
5. Postgres logical replication does not copy schema changes or sequence values. Add a column on the subscriber first, and sync sequences before a cutover.
6. A published table needs a primary key or replica identity, or its updates and deletes fail on the source.

## Analytics and HTAP

1. Start with indexes, materialized views, or a read replica.
2. Move to a separate analytical store only when reports still hurt the application. One engine for both (HTAP) is a vendor choice for the owner.

## In-database compute

1. Put integrity in constraints. Use triggers and stored functions only for rules that every writer must obey.
2. Keep them in migrations, with tests.
3. No network calls inside a trigger.

   Wrong: call an email API from a trigger
   Correct: insert an outbox row and send from a worker
