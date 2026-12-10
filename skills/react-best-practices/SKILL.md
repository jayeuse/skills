---
name: react-best-practices
description: "Build or review React and Next.js apps in TypeScript: fixed conventions, a starter app that pairs with the FastAPI starter, data fetching, forms, accessibility, security, and tests. Use when creating a frontend project, or creating, refactoring, or reviewing React components, hooks, pages, state, data fetching, forms, UI behavior, or frontend tests. Requires reading the matching reference files before acting."
metadata:
  sources:
    - "Next.js documentation (MIT)"
    - "vercel-labs/agent-skills react-best-practices and composition-patterns (ideas only)"
    - "deckardger/tanstack-agent-skills tanstack-query (MIT)"
    - "leejpsd/typescript-react-nextjs-patterns (MIT)"
    - "backnotprop/pstack typescript-best-practices (MIT)"
    - "schalkneethling/webdev-agent-skills frontend security and testing (MIT)"
    - "addyosmani/web-quality-skills accessibility (MIT)"
    - "affaan-m/ecc react-testing (MIT)"
    - "shadcn-ui/ui shadcn skill (MIT)"
---

# React Best Practices

Keep every frontend looking the same. `assets/starter/` is the canonical code. The project's code, design, and `AGENTS.md` win over this skill.

## STOP: read the references first

**This page alone is not enough for any task.** Before your first edit, command, or answer about the task:

1. Load the TypeScript language skill and follow its own reading gate. Types, promises, errors, and tooling live there, not here.
2. Find **every** row below that matches. Usually several do.
3. Open each of those files now, in full. What you remember about the topic does not count.
4. Write `References read: <files>` before your first change, including the TypeScript ones.
5. If a file or skill cannot be opened, stop and say so. Do not continue without it.

The language skill is required. Any other neighbouring skill is optional: if it is not installed, or does not match this stack, say so and follow the project.

| If the task involves | Read |
|---|---|
| Error format, list filtering or sorting, logging, audit, retries, config | also an app conventions skill, if installed |
| Sign-in, sessions, passwords, roles | also a sign-in skill, if installed |
| Components, props, hooks, effects | `references/components.md` |
| Fetching, caching, mutations, any state | `references/data-and-state.md` |
| Calling the API, or anything that depends on its shapes or errors | `references/api-contract.md` |
| Changing the API as well | also load the skill for that API's framework, if there is one |
| A backend other than the FastAPI starter | `references/api-contract.md`; adapt the error shape in `lib/api.ts` and the list shape in `lib/page.ts` |
| Changing stored data or schema | also load a database skill, if installed |
| Forms and input | `references/forms.md` and `references/accessibility.md` |
| Anything the user sees: markup, layout, loading, empty and error states | `references/ui.md` and `references/accessibility.md` |
| A Next.js project | `references/nextjs.md` |
| A Vite project | `references/vite.md` |
| Auth, tokens, HTML or links from data, redirects, environment variables, uploads | `references/security.md` |
| Slowness, bundle size, long lists | `references/performance.md` |
| Writing or fixing tests | `references/testing.md` and `assets/starter/src/test/` |
| A new project | `components`, `data-and-state`, `api-contract`, `nextjs`, `ui`, `accessibility`, `security`, `testing`, and `assets/starter/README.md` |

   Wrong: add a form from memory
   Correct: `References read: forms.md, accessibility.md, ui.md, data-and-state.md, nextjs.md`, then write it

## When to use

**Use when:** building, refactoring, or reviewing a React web app.

**Do not use when:** the app is React Native; the task is only visual design (use the project's design skill) or only backend work.

## Project conventions

None. This skill works in any project. The project's `AGENTS.md` and code take priority over it.

## Owns / Does not own

| Owns | Does not own (owner) |
|---|---|
| Components, state, data fetching, forms | Visual design and UX structure (UI design skill, `ui-ux-pro-max`, `impeccable`, the project's design) |
| Client-side security, accessibility, tests | API, authentication, authorization (the backend's skill) |
| Frontend layout and naming | Schema and data (database skill) |
| | Images, CI/CD, hosting (deployment skill) |

## Skill instructions

### Conventions

Apply these to new projects. In an existing project, follow its conventions and do not convert them unasked.

| Topic | Convention |
|---|---|
| Framework | Next.js App Router. An existing Vite app stays Vite |
| Layout | `src/app/` routes only; `src/features/<resource>/` with `schema.ts`, `api.ts`, `queries.ts`, `components/`; shared code in `src/components/` and `src/lib/` |
| Names | `kebab-case` files, `PascalCase` components, resources named as in the API (`note`), hooks like `useCreateNote` |
| API | Same-origin `/api/v1`; every call goes through `lib/api.ts`; every response body is parsed with Zod |
| Server data | TanStack Query with a key factory per feature |
| URL state | Page, filters, and sort live in the query string |
| Forms | Native `<form>`, `FormData`, Zod |
| Lists | `limit` and `offset`, `{ total, items }`, 20 per page |
| Errors | `ApiError` from the API's problem details; `LoadError` maps each status; show the request ID |
| Styling | Tailwind. shadcn only if the project has it |
| Tests | Vitest, Testing Library, MSW; Playwright for real-browser flows |

   Wrong: `components/NoteList.tsx` calling `fetch("http://localhost:8000/notes")`
   Correct: `features/note/components/note-list.tsx` using `noteListQuery`

### Rules that always apply

1. Compute what can be computed during render. Do not store it in state or sync it with an effect.
2. Server data lives only in the query cache. Do not copy it into `useState`.
3. Hiding a button is not authorization. The API must refuse.
4. Never put a secret in browser code or in a `NEXT_PUBLIC_` or `VITE_` variable.
5. Do not render unsanitized HTML, and do not keep login tokens in web storage.
6. Every view that loads data handles waiting, empty, error, and success.
7. Use native elements with labels. Everything works with a keyboard.
8. When the session ends, hide the user's data. A destructive action asks first.

   Wrong: `const [total, setTotal] = useState(0); useEffect(() => setTotal(sum(items)), [items]);`
   Correct: `const total = sum(items);`

### Procedure

1. Read the matching references (top of this page).
2. New project: copy `assets/starter/` into an empty folder (`cp -r <skill>/assets/starter/. <project>/`) and follow its `README.md`. Never copy it over existing code.
3. Existing project: read its `AGENTS.md`, `package.json`, design files, and the code next to the change.
4. Check the installed versions. Next.js ships matching docs in `node_modules/next/dist/docs/`.
5. Run the TypeScript skill's checks. For visible changes, try them in a real browser at desktop and phone width. Report what did not run.

## Checklist

- [ ] `References read:` names every matching file, and each was opened in this task.
- [ ] No derived state or server data copied into state.
- [ ] The TypeScript language skill's checklist passes.
- [ ] Waiting, empty, error, and success states exist and match the design.
- [ ] Labels, keyboard use, and error messages work.
- [ ] No secret, token, or unsanitized HTML reaches the browser.
