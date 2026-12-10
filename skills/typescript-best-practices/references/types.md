# Types

## `any` and `unknown`

1. Never use `any`, including inside generics (`Record<string, any>`, `Promise<any>`).
2. Annotate a source that returns `any` as `unknown` at once, then parse it.
3. `unknown` is not for parameters, returns, or stored values inside the program. Its places are the point of entry and `catch` variables.
4. Do not disable the lint rules. Wrap an untyped library in one typed module.

## Modelling

1. Parse outside data with a schema and derive the type with `z.infer`. Do not write the same shape twice.
2. Model variants as a discriminated union, not a bag of optional fields. Prove every case with a `never` assignment.
3. Narrow with the discriminant, `in`, `typeof`, or `instanceof`. A type guard must really check what it claims.
4. Use `satisfies` to check a value without widening it.
5. Use union types, not `enum`.
6. Mark a field optional only if it is really absent sometimes.
7. Derive types (`Pick`, `Omit`, `ReturnType`) before declaring new ones.
8. Prefer simple types. Conditional and mapped types are for libraries.

Zod 4: `z.uuid()`, `z.email()`, `z.iso.datetime()`, `z.flattenError(error)`.

   Wrong: `type State = { loading?: boolean; data?: User; error?: Error };`
   Correct: `type State = { kind: "loading" } | { kind: "ready"; data: User } | { kind: "failed"; error: Error };`
