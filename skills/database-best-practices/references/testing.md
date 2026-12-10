# Testing against a database

1. Run integration tests on the same engine and major version as production. SQLite does not stand in for Postgres or MySQL.
2. Use a disposable database. Destructive test setup refuses to run unless the target is clearly a test one.
3. Connect as the application role. As owner or superuser, row security and grants go untested.
4. Assert that the database rejects bad rows: duplicates, orphans, cross-tenant references.
5. For each protected table, test that another tenant or user cannot read or change its rows.
6. Test races with two real connections that commit. One shared session or a rolled-back wrapper hides them.
7. Test migrations from empty, and from the previous release with data. Then check that models and schema agree.
8. Keep tests independent, with their own data.

   Wrong: row security tests that connect as `postgres` (every test passes with no policy at all)
   Correct: connect as the application role, and see the test fail when the policy is removed
