# CORS, headers, secrets, encryption

## CORS

1. Serve the web app and the API from one origin, through a proxy. Then send no CORS headers.
2. If two origins are required: list them exactly. Never `*` with credentials, never copy the request's `Origin` back.
3. CORS limits browsers only. It is not authentication, authorization, or CSRF protection.

## Response headers

Set them once, at the proxy.

| Header | Value |
|---|---|
| `Strict-Transport-Security` | `max-age=31536000`, once HTTPS is certain to stay |
| `X-Content-Type-Options` | `nosniff` |
| `Content-Security-Policy` | At least `frame-ancestors 'none'`; a full policy per frontend |
| `Referrer-Policy` | `strict-origin-when-cross-origin`; `no-referrer` on reset pages |
| `Cache-Control` | `no-store` on private data |

## Secrets

1. Environment or a secret store. Never in code, images, logs, URLs, or the browser bundle.
2. Different in every environment and every installation.
3. A leaked secret is rotated first, then removed.

## Encryption

1. TLS on every connection that crosses a network.
2. Disk or volume encryption where the platform offers it.
3. Encrypt single fields only for a named threat, with the key outside the database, and a plan for rotating it.
4. Passwords are **hashed**, not encrypted.
5. Use a maintained library. Never design a scheme.

## Input limits

Bound body size, string length, list size, page size, and upload types. Store uploads outside the code, under names you generate.
