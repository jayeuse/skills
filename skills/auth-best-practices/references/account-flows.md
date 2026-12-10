# Account flows

## Sign-in

1. One message and one status for unknown user, wrong password, locked, and disabled.
2. For an unknown user, still verify against a dummy hash, so timing says nothing.
3. Count failures per account, adding in the database so parallel guesses cannot overwrite each other.
4. After 5, delay further attempts, doubling up to about 15 minutes. Avoid permanent lockout: anyone could lock a colleague out.
5. Add an IP limit at the edge as a second layer.
6. A success resets the count.

   Wrong: "No account with that email"
   Correct: "Wrong username or password, or too many attempts. Try again later."

## Password change

Require the current password, count its failures too, apply the password rules, end other sessions, and issue a new token.

## Reset

1. A random single-use code, stored hashed, tied to one user, valid about an hour.
2. Same answer and timing whether the account exists.
3. Build links from the configured public address, never from the request's `Host`.
4. The reset page sends `Referrer-Policy: no-referrer`.
5. Check the new password before using up the code.
6. Do not sign in automatically. End all sessions, and tell the user.
7. Limit requests; do not lock the account because of them.

No email (offline sites): an administrator creates the code and hands it over. The administrator never chooses or sees the user's password.

## Accounts

1. Administrators create them. Open registration only when the product needs it, with email verification and a limit.
2. A new user sets a password with a one-time code, not a shared initial password.
3. The first administrator comes from a command run on the server. No default account, no password in settings.
4. Disable rather than delete, so history keeps its meaning. Disabling ends sessions at once.
5. Administrators cannot remove their own access, so one always remains.
6. Changing an email address: sign in again, notify the old address, confirm the new one.

## Record

Sign-in success and failure, logout, password change, reset issued and used, user created, changed, disabled, and role changes: who, to whom, when, outcome, request ID. Never the secret.
