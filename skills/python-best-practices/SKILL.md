---
name: python-best-practices
description: "Language rules for any Python work: scripts, command-line tools, bots, libraries, and services. Project setup with uv, Ruff, mypy, and pytest, strict types with no Any, errors, logging, files, subprocesses, time, and async. Use when writing, refactoring, or reviewing any .py file, including FastAPI code. Requires reading the matching reference files before acting."
metadata:
  sources:
    - "wshobson/agents python-development skills (MIT)"
    - "astral-sh/claude-code-plugins uv and ruff skills (Apache-2.0)"
    - "backnotprop/pstack typescript-best-practices, for boundary typing ideas (MIT)"
---

# Python Best Practices

How Python is written here, whatever the framework. The project's code and `AGENTS.md` win over this skill.

## STOP: read the references first

**This page alone is not enough for any task.** Before your first edit, command, or answer about the task:

1. Find **every** row below that matches. Usually several do.
2. Open each of those files now, in full. What you remember about the topic does not count.
3. Write `References read: <files>` before your first change.
4. If a file cannot be opened, stop and say so. Do not continue without it.

| If the task involves | Read |
|---|---|
| Writing or changing any function, class, or data shape | `references/types.md` |
| Exceptions, logging, retries, or calls to other systems | `references/errors-and-logging.md` |
| Files, paths, subprocesses, dates and times, secrets | `references/io-and-time.md` |
| `async`, threads, or concurrency | `references/async.md` |
| A new project or script, dependencies, settings, or tests | `references/project.md` and `assets/pyproject.toml` |

   Wrong: write a script from memory
   Correct: `References read: types.md, io-and-time.md, project.md`, then write it

## When to use

**Use when:** writing or reviewing Python.

**Do not use when:** no Python is involved. A framework or database task also needs the skill for that topic.

## Project conventions

None. This skill works in any project. The project's `AGENTS.md` and code take priority over it.

## Owns / Does not own

| Owns | Does not own (owner) |
|---|---|
| Types, errors, logging, async, tooling | Routes, models, API contract (framework skill) |
| Project setup, dependencies, test naming | Test method and red-green order (testing workflow) |

## Skill instructions

### Conventions

For new projects. An existing project keeps its own tools.

| Topic | Convention |
|---|---|
| Version | Python 3.14 |
| Environment | uv: `pyproject.toml`, committed `uv.lock`, `uv run` |
| Lint and format | Ruff, 88 columns |
| Types | mypy `strict` with `disallow_any_explicit` |
| Tests | pytest, `tests/test_<module>.py`, `test_<action>_<condition>` |
| Names | `snake_case` modules; absolute imports |

### Rules that always apply

1. **`Any` is banned.** Use a real type; use `object` only where data enters, and parse it in the same function.
2. Do not add `# type: ignore` or `cast()` to silence an error. Fix the type.
3. Catch specific exceptions. Never swallow one.
4. Open anything that needs closing with `with`.
5. Secrets come from the environment and never reach code, logs, or messages.
6. Give every network call a timeout.
7. Times are timezone-aware.

   Wrong: `def load(path) -> dict: ...` with `except Exception: return {}`
   Correct: a typed return, and `except FileNotFoundError` only where missing is expected

### Procedure

1. Read the matching references (top of this page).
2. Read the project's `pyproject.toml` and the code next to the change.
3. Run `uv run ruff check`, `uv run ruff format --check`, `uv run mypy`, and the focused tests. Report what did not run.

## Checklist

- [ ] `References read:` names every matching file, and each was opened in this task.
- [ ] No `Any`, new `# type: ignore`, or `cast()`.
- [ ] No swallowed exception or unclosed resource.
- [ ] Ruff, mypy, and focused tests pass, or the gap is reported.
