# skills

13 agent skills for building and running web applications. Each skill is a `SKILL.md` file with the references and starter files that it needs.

## Install

With the [`skills` CLI](https://github.com/vercel-labs/skills), for Claude Code, Codex, OpenCode, Cursor, and other agents:

```bash
npx skills add jayeuse/skills                        # pick from a list
npx skills add jayeuse/skills --skill tdd-workflow   # one skill
```

As a Claude Code plugin:

```bash
claude plugin marketplace add jayeuse/skills
claude plugin install dev-skills@jayeuse
```

Use one of the two methods.

## Skills

| Skill | Use it to |
|---|---|
| [`sdd-workflow`](skills/sdd-workflow) | Agree what to build before you build it |
| [`tdd-workflow`](skills/tdd-workflow) | Write the test first, and see it fail |
| [`debugging-best-practices`](skills/debugging-best-practices) | Find the cause of a bug before you change code |
| [`code-review-rules`](skills/code-review-rules) | Review changes, and answer review comments |
| [`app-conventions`](skills/app-conventions) | Handle errors, pagination, retries, logs, and config one way |
| [`auth-best-practices`](skills/auth-best-practices) | Build sign-in, sessions, and permissions |
| [`fastapi-best-practices`](skills/fastapi-best-practices) | Build FastAPI apps with SQLModel |
| [`python-best-practices`](skills/python-best-practices) | Write typed, checked Python |
| [`react-best-practices`](skills/react-best-practices) | Build React and Next.js apps |
| [`typescript-best-practices`](skills/typescript-best-practices) | Write strict TypeScript |
| [`database-best-practices`](skills/database-best-practices) | Design, query, and migrate databases |
| [`supabase-best-practices`](skills/supabase-best-practices) | Build on Supabase |
| [`deployment-best-practices`](skills/deployment-best-practices) | Deploy and run web apps |

`supabase-best-practices` also uses the official [`supabase`](https://github.com/supabase/agent-skills) and [`supabase-server`](https://github.com/supabase/server) skills, if you install them.

## Versions

Each skill has a `VERSION` file with a number in the form `x.y.z`. It is the only version of the skill. A new skill starts at `0.0.1`. Raise the number on each change to the skill. CI fails if a skill changes and its number does not go up.

- Correct: you edit `skills/tdd-workflow/SKILL.md` and change `VERSION` from `0.0.1` to `0.0.2`.
- Wrong: you edit a reference file and keep the same `VERSION`.

To check before you push:

```bash
python3 scripts/check_versions.py origin/main
```

## Sources and license

These skills are adapted from, or informed by, the work in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). This repository is under the [MIT License](LICENSE).
