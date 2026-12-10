# Performance

Measure first (React Profiler, Lighthouse). Fix in this order.

1. **Waterfalls:** start independent requests together, and stream slow parts behind `<Suspense>`.
2. **Bundle:** load heavy, rarely used parts with `next/dynamic` or `import()`; avoid large barrel imports (or list them in `optimizePackageImports`); load analytics after hydration.
3. **Rendering:** move state down or pass `children` before memoizing. With React Compiler on, do not add manual memoization. Without it, memoize only a measured cost.
4. **Heavy updates:** keep typing responsive with `useDeferredValue` or `useTransition`.
5. **Long lists:** paginate; virtualize when hundreds of rows must be on screen.
6. **Assets:** `next/image` with `sizes`, and `next/font`.

For detailed rules, load `vercel-react-best-practices` from the skill library if it is installed.

   Wrong: wrap every component in `memo`
   Correct: profile, then fix the component that is slow
