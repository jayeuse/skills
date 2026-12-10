# Passwords

## Storage

1. Argon2id, at least 19 MiB memory, 2 iterations, 1 thread. Keep the library's defaults when they are higher.
2. Only for existing systems: scrypt, or bcrypt with cost 10 or more and its 72-byte limit enforced.
3. The library makes a unique salt for each password.
4. When parameters or the algorithm change, rehash at the next successful sign-in.
5. A pepper, if used, lives outside the database. Changing it forces resets.

   Wrong: `sha256(password + salt)`
   Correct: `password_hasher.hash(password)`

## Rules for choosing one

| Rule | Value |
|---|---|
| Minimum | 15 characters when it is the only factor; 8 with multi-factor |
| Maximum | Accept at least 64; cap around 128 to limit hashing cost |
| Characters | Any, including spaces and Unicode (normalize to NFC) |
| Composition | None required |
| Expiry | Never on a schedule; force a change only after a compromise |
| Blocklist | Refuse common and leaked passwords, the username, and the app's name |
| Entry | Allow paste and password managers |

Never truncate. No hints and no security questions. Say why a password was refused.

15 characters surprises users. Suggest a short sentence, or add multi-factor and allow 8. A leaked-password list that needs the internet does not work on an offline site; ship a local one.
