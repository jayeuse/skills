# CI and CD

## Pipeline

| Order | Job | Contains |
|---|---|---|
| 1, in parallel | `api` | lockfile install, lint, format, types, tests, migrations on the production database engine, `alembic check` |
| 1, in parallel | `web` | lockfile install, lint, types, tests, format (native also: build) |
| 2, Compose | `images` | build both images; publish only on `main` |

1. Run on every pull request and on pushes to `main`.
2. Build the production images on pull requests too. A Dockerfile built only at release breaks at release.
3. Compose: publish images only from `main`, tagged with the full commit SHA. Never deploy `latest`.
4. Build once. The tested image is the one that runs everywhere; only settings differ.
5. Require the checks to pass before a merge to `main`, and block force pushes.

   Wrong: `image: app:latest` (you cannot tell what runs, or go back)
   Correct: `image: ghcr.io/owner/repo/api:4f9c2e1...`

## Speed

Target 5 minutes or less.

1. Cache dependencies by lockfile (`enable-cache: true`, `cache: npm`).
2. Cancel old runs of the same pull request with `concurrency`. Never cancel runs on `main`.
3. Set `timeout-minutes` on every job.
4. Measure before you optimize. Do not remove a check to save time.
5. Add path filters only when slow jobs run for unrelated changes. A skipped required check can block a merge.
6. If image builds dominate, add a layer cache (Buildx with the GitHub Actions cache backend).

## Workflow security

1. `permissions: { contents: read }` at the top. Add write scopes only on the job that needs them.
2. Pin third-party actions to a full commit SHA with the version in a comment. `actions/*` may use a major tag.
3. Never put `${{ github.event.* }}` or `${{ github.head_ref }}` inside `run:`. The text becomes shell code.

   Wrong: `run: echo "${{ github.event.pull_request.title }}"`
   Correct: `env: { TITLE: "${{ github.event.pull_request.title }}" }` and `run: echo "$TITLE"`

4. Do not use `pull_request_target` or `workflow_run` to run code from a pull request. They hold secrets and a write token.
5. `persist-credentials: false` on checkout unless the job pushes.
6. No production secrets in CI. Test credentials are throwaway values.
7. No self-hosted runner on a public repository.

## Automatic deploys

Start with a manual `deploy.sh`. Automate only when releases are frequent. Then:

1. A GitHub environment named `production` with required reviewers.
2. A deploy key that can run only the deploy.
3. One deploy at a time (`concurrency` without cancel).
4. The job fails when the health check fails.

## When CI fails

| Symptom | Likely cause |
|---|---|
| `uv sync --locked` or `npm ci` fails | Lockfile not updated or not committed |
| Passes locally, fails in CI | Different versions, a missing variable, or an order-dependent test |
| `alembic check` fails | A model changed without a migration |
| Image build cannot find a file | `.dockerignore`, or a path the Dockerfile does not copy |
| Push to the registry denied | The job lacks `packages: write`, or the package is not linked to the repository |

Read the failing step, reproduce it with the same command, and fix the cause. Do not skip the test, lower the rule, or rerun until it passes.
