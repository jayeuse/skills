# Projects, scripts, and tests

## Setup

1. New project: `uv init`, then copy the settings from `assets/pyproject.toml`.
2. Add dependencies with `uv add` (`uv add --dev` for tools). Do not use `pip` in a uv project.
3. A single-file script declares its dependencies inline (`uv add --script`) and runs with `uv run`.
4. In a Poetry or PDM project, use that tool.
5. Look at a new dependency before adding it. Prefer the standard library for small needs.
6. Keep the layout flat. Add a package folder when there is a real second area.
7. Format only the files you change in a project that does not already use Ruff.

## Tests

1. Name tests `test_<action>_<condition>`.
2. Test failure paths, not only success.
3. Use `tmp_path` for files, and fake only what you cannot run.
4. Never `sleep`, and never compare two clock reads for order. Set the time yourself.
5. Tests do not depend on each other or on order.

   Wrong: `pip install requests` in a uv project
   Correct: `uv add requests`
