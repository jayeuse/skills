# Web starter

Expects a notes API at `/api/v1/notes`.

1. Copy `.env.example` to `.env.local`.
2. Run `npm install`. Commit `package-lock.json`.
3. Start the API on port 8000.
4. Run `npm run dev` and open `http://localhost:3000/notes`.

The list page adds and deletes notes. Each note's page edits, archives, and deletes it.

The page asks you to sign in until the API has real authentication.

`note` is an example feature. Replace it with your first resource.

## Checks

```bash
npm run lint
npm run typecheck
npm test
npm run format:check
npm run build
```
