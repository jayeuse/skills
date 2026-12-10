# Security

1. The user controls the browser. The API enforces authentication, authorization, and validation.
2. Keep session tokens in `HttpOnly`, `Secure`, `SameSite` cookies, not `localStorage` or `sessionStorage`.
3. Cookie sessions need CSRF protection on requests that change data. Add the header the API requires in `lib/api.ts`. If the API has no protection, tell the user.
4. React escapes text. `dangerouslySetInnerHTML` needs a maintained sanitizer.
5. Check the scheme of any link or image URL that comes from data (`https:`, `http:`, `mailto:`).
6. Redirect parameters accept only paths inside the app.
7. Check `event.origin` for `postMessage`.
8. Do not store sensitive data in web storage. Version stored keys, validate on read, and handle thrown errors.
9. Do not log tokens or personal data, and do not show stack traces to users.
10. Upload checks in the browser are for convenience. The server checks type, size, and name.
11. Set a Content Security Policy and security headers for anything public.

   Wrong: `router.push(searchParams.get("next") ?? "/")`
   Correct: use it only if it starts with `/` and not `//` or `/\`
