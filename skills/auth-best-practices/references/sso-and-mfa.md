# SSO and multi-factor

## Single sign-on (Google, Microsoft, others)

Use it when the organization already has accounts there. An offline site cannot.

1. OpenID Connect, authorization code flow with PKCE, through a maintained library.
2. Check `state` and `nonce`. Validate signature, `iss`, `aud`, and `exp`.
3. Identify the account by `iss` **plus** `sub`. Never link accounts by email address alone.
4. After the provider confirms, create your own server session, as for a password.
5. Roles stay in your database, or come from an agreed mapping of groups.
6. Allow only the organization's tenant or domain.
7. Keep one local emergency administrator, protected and monitored.
8. Register exact redirect addresses.

   Wrong: trust the email in the token and sign in that user
   Correct: match (`iss`, `sub`); linking an existing account needs a signed-in user

## Multi-factor

Require it for administrators, and for anything reachable from the internet that holds sensitive data.

| Method | Notes |
|---|---|
| Passkeys / security keys | Best; resists phishing. Require user verification and check it on the server |
| Authenticator app (TOTP) | Accept the current and at most the previous step; refuse a reused code; encrypt the seed |
| SMS | Avoid |

1. Give one-time recovery codes, stored hashed.
2. Changing factors needs an existing factor, not only a session. Notify the user.
3. Password reset must not skip multi-factor.
4. Limit code attempts.
