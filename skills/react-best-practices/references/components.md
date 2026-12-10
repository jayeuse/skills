# Components and hooks

## Composition

1. Split by responsibility, not by line count: data, state, and presentation should be easy to find.
2. Never define a component inside another component. It remounts on every render and loses focus and state.
3. When boolean props multiply (`isEditing`, `isCompact`), make explicit variant components and share their parts.
4. Prefer `children` for structure. Use a render prop only when the parent must pass data to it.
5. Use compound components with context only for multi-part widgets such as tabs or a composer.
6. In React 19, `ref` is a normal prop (no `forwardRef`), and `<Context value={...}>` is the provider.
7. Use stable IDs as keys. An index key is safe only for a list that never reorders or changes.
8. With a number, write `count > 0 && ...`. `count && ...` renders `0`.

## Typing components

1. Mark a prop optional only if callers really omit it. Type `children` as `ReactNode`.
2. A component that wraps an element extends its native props and passes the rest through.
3. Callback props receive values, not DOM events.
4. Create context as `T | null` and read it through a hook that throws outside the provider.

## State and effects

1. An effect synchronizes with something outside React: a subscription, timer, or DOM API. Nothing else.
2. Work caused by a user action goes in the event handler.
3. To reset state when an entity changes, give the component a `key`.
4. When the next state depends on the previous one, pass a function: `setItems((current) => [...current, item])`.
5. Clean up every listener, timer, and subscription. Development mode runs effects twice to expose a missing cleanup.
6. Depend on primitive values, not on objects or functions created during render.
7. For logic that must read the latest props without restarting an effect, use `useEffectEvent` (React 19.2+). Do not list it as a dependency.
8. Start app-wide setup once at module level, not in an effect.

   Wrong: `useEffect(() => { if (submitted) send(data); }, [submitted]);`
   Correct: call `send(data)` in the submit handler
