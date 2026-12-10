# Projects and dependencies

1. New project: copy `assets/` (`package.json`, `tsconfig.json`, `eslint.config.mjs`), then `npm install`. A framework starter brings its own: use that instead.
2. Commit `package-lock.json`. Use `npm ci` in CI. Follow the project's package manager if it differs.
3. Look at a new dependency before adding it. Prefer the platform for small needs.
4. Do not add barrel files that re-export a folder.
5. Read environment variables once, parse them with a schema, and fail at startup.
6. Do not log with `console.log` in shipped code.
7. Tests sit beside the code or in `tests/`, matching the project. Do not use `setTimeout` to wait.

   Wrong: `process.env.API_URL!` in ten files
   Correct: one `env.ts` that parses `process.env` and exports typed values
