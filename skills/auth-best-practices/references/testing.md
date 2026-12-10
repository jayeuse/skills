# Auth tests

Test what must be **refused**. A working login proves little.

## Sign-in and session

1. The cookie has `HttpOnly`, `Secure`, `SameSite`, `Path=/`.
2. Unknown user and wrong password give the same status and message.
3. The database holds only a hash of the token.
4. After logout, the old cookie is refused.
5. Idle and total timeouts refuse the session.
6. Repeated failures delay even the right password, and access returns later.

## Accounts

7. A password change needs the current one and ends other sessions.
8. Weak passwords are refused.
9. A reset code works once, expires, and ends sessions.
10. Disabling a user ends their sessions.

## Permissions

11. Every non-public route refuses a request with no session. Check them all, from the route list.
12. A member is refused every admin action.
13. User B cannot read, change, delete, list, or count user A's data.
14. Owner or role sent in a request body has no effect.

## Cross-site

15. A change with `Sec-Fetch-Site: cross-site`, `same-site`, or a foreign `Origin` is refused.

## Records

16. Security events are written, and contain no password or token.

   Wrong: one test that logs in and asserts 200
   Correct: that, and the refusals above

Use real hashing and a real database in these tests. A mocked auth dependency is for testing other features, never for testing auth.
