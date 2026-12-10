# Vite (existing single-page apps)

1. Everything ships to the browser. There is no server-only code; secrets stay in the API.
2. Only `VITE_` variables reach the code, and all of them are public.
3. In development, proxy `/api` with `server.proxy` so calls stay same-origin.
4. Use the project's router. Load route components lazily.
5. The web server must return `index.html` for app routes, and must not for `/api`.
6. The other references apply. Skip `nextjs.md`.

   Wrong: `VITE_API_SECRET=...`
   Correct: the browser calls the API with the user's session, and the API holds the secret
