---
name: typescript-best-practices
description: "Language rules for any TypeScript work: Node scripts, command-line tools, bots, libraries, and apps. Compiler and lint settings, no any, modelling data and states, checking outside data, promises, errors, and dependencies. Use when writing, refactoring, or reviewing any .ts or .tsx file, including React code. Requires reading the matching reference files before acting."
metadata:
  sources:
    - "backnotprop/pstack typescript-best-practices (MIT)"
    - "leejpsd/typescript-react-nextjs-patterns (MIT)"
    - "wshobson/agents typescript-advanced-types (MIT)"
---

# TypeScript Best Practices

How TypeScript is written here, whatever the framework. The project's code and `AGENTS.md` win over this skill.

## STOP: read the references first

**This page alone is not enough for any task.** Before your first edit, command, or answer about the task:

1. Find **every** row below that matches. Usually several do.
2. Open each of those files now, in full. What you remember about the topic does not count.
3. Write `References read: <files>` before your first change.
4. If a file cannot be opened, stop and say so. Do not continue without it.

| If the task involves | Read |
|---|---|
| Any type, data shape, or compile error | `references/types.md` |
| Promises, errors, or calls to other systems | `references/async-and-errors.md` |
| A new project, dependencies, modules, settings, or tests | `references/project.md` and `assets/` |

   Wrong: fix a type error from memory
   Correct: `References read: types.md`, then fix it

## When to use

**Use when:** writing or reviewing TypeScript.

**Do not use when:** no TypeScript is involved. A framework task also needs the skill for that framework.

## Project conventions

None. This skill works in any project. The project's `AGENTS.md` and code take priority over it.

## Owns / Does not own

| Owns | Does not own (owner) |
|---|---|
| Types, promises, errors, tooling | Components, state, UI (framework skill) |
| Project setup and dependencies | Test method and red-green order (testing workflow) |

## Skill instructions

### Conventions

For new projects. An existing project keeps its own tools.

| Topic | Convention |
|---|---|
| Compiler | `strict` and `noUncheckedIndexedAccess` |
| Packages | npm with a committed lockfile; `npm ci` in CI |
| Lint and format | ESLint with type information; Prettier, 100 columns |
| Outside data | Parsed with Zod |
| Modules | `kebab-case` files; named exports, unless a framework requires a default |
| Tests | Vitest |

### Rules that always apply

1. **`any` is banned**, written or inherited (`JSON.parse`, `response.json()`, untyped libraries).
2. `unknown` appears only where data enters, and is parsed in the same function.
3. No `as`, `!`, or `@ts-ignore` to silence the compiler. `as const` is fine.
4. Await or handle every promise.
5. Throw `Error` objects, and do not swallow them.
6. Secrets come from the environment and never reach logs or shipped code.

   Wrong: `const user = (await response.json()) as User;`
   Correct: `const body: unknown = await response.json(); const user = userSchema.parse(body);`

### Procedure

1. Read the matching references (top of this page).
2. Read `package.json`, `tsconfig.json`, and the code next to the change.
3. Run lint, `tsc --noEmit`, and the focused tests. Report what did not run.

## Checklist

- [ ] `References read:` names every matching file, and each was opened in this task.
- [ ] No `any`; `unknown` only at the point of entry; no `as`, `!`, or `@ts-ignore` added.
- [ ] No unhandled promise or swallowed error.
- [ ] Lint, type check, and focused tests pass, or the gap is reported.
