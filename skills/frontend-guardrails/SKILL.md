---
name: frontend-guardrails
description: React/Next.js/TypeScript team guardrails — small reusable components, strict typing (no any, no unknown casts), avoid useState/useEffect in favour of dependency injection, layered data flow (API → hook → component), and test-by-text with minimal component mocking. Loads as a concise index; defers to the installed vercel-react-best-practices skill for performance topics. Use at the start of any frontend work or review.
author: ffinlo
---

# Frontend Guardrails

A compact set of principles to keep frontend work on-rails — team best practices, not framework-specific mandates. The goal is to surface the *why* behind common review feedback so code turns up clean the first time.

**Primary source**: team practice (core points below).
**Supplementary source**: the installed `vercel-react-best-practices` skill — 70 rules with per-rule detail (why it matters, ❌ / ✅ code examples, context) at `~/.claude/skills/vercel-react-best-practices/rules/<rule-name>.md`. Invoke it directly when performance work is in scope.

---

## When to use

- Starting any React / Next.js / TypeScript work
- Reviewing a PR for frontend code quality
- When a teammate asks "does this follow our standards?"

Load this skill first; open specific references only when the task touches them. Do not pre-load the full Vercel rule set.

---

## 0. This skill owns principles, not a specific stack

These guardrails apply across every frontend repo on this machine. They describe **how to shape code** (component size, typing, layering, testing) — they do **not** prescribe which router, form lib, bundler, package manager, or component library to use. Those choices live with each repo.

Before applying a stack-specific idiom, check — in order:

1. The current repo's `CLAUDE.md` (often at repo root).
2. The current repo's `package.json` — which runtime (`bun` vs `yarn` vs `pnpm`), framework (Next vs Vite vs Remix), router, state lib, test runner, Zod/TW major version.
3. Existing code in the repo as the tiebreaker.

If this skill and the repo's own `CLAUDE.md` / code disagree on a stack specific (e.g. "always use TanStack Router" vs a Next.js App Router repo), **the repo wins**. Don't migrate a repo to match the skill's examples.

Examples currently live on this machine:

| Repo | Stack shape |
|---|---|
| `example-app/spa` | Bun, Vite 8, React 19, TS 6, Tailwind 4, Zod 4, TanStack Router (code-based), shadcn/ui, Vitest + MSW |
| `example-web` | Yarn, Next.js + Turbopack, Jest, Playwright (different Zod/hook-form majors) |

Same *principles* (small components, no `any`, layered data flow, test by text) apply to both. The *imports and idioms* don't.

---

## 1. Core principles

### Components — small and reusable
- One concern per component. If a component handles layout **and** modal state **and** a mutation, split it.
- Prefer composition: a view component orchestrates layout; an `*Actions` / `*Footer` / `*Fields` component owns a specific interaction.
- Max ~200 lines per component file, ~50 lines per function. Past that, decompose.
- Don't define components inside components (new identity each render → remounts) — see `vercel-react-best-practices/rules/rerender-no-inline-components.md`.
- Avoid creating a new component for one-time presentational JSX; hoist static JSX instead — see `vercel-react-best-practices/rules/rendering-hoist-jsx.md`.

### Strict typing — no `any`, avoid `unknown` casts
- `any` is banned. Full stop.
- `unknown` is acceptable at boundaries (JSON parse, third-party returns) but **never cast it blindly** — narrow with type guards, `zod.parse`, `instanceof`, or `typeof`.
- Prefer `type` over `interface` for uniformity; derive types from schemas via `z.infer` wherever a validator exists.
- Types are for catching mistakes, not for silencing them. A cast (`value as TFoo`) is a signal to stop and narrow properly.

### Avoid `useState` and `useEffect` — prefer dependency injection
The default stance: when you reach for `useState` or `useEffect`, pause and ask whether the value can come in as a prop or the side-effect can live at a higher layer (a hook, a parent, or the server).

- **Props over state.** If a parent already knows the value, pass it in. Don't mirror props into state.
- **Derive, don't duplicate.** Derive values during render (`const total = items.reduce(...)`) rather than syncing them in a `useEffect` — see `rules/rerender-derived-state-no-effect.md`.
- **Effects for synchronisation only.** `useEffect` is for synchronising with something *external* (DOM, subscription, browser API). If the trigger is a user interaction, it belongs in an event handler — see `rules/rerender-move-effect-to-event.md`.
- **Server state lives in a query cache**, not in `useState`. Use TanStack Query / SWR / equivalent.
- **Form state lives in the form library** (React Hook Form `useFormContext`), not `useState`.
- **URL state lives in search params**, not `useState`, when it should survive refresh or be shareable.
- When you genuinely need local UI state (hover, toggle, open/close), `useState` is fine — but check the above options first.

If `useEffect` dependencies would include non-primitives, split hooks or normalise to primitive deps — see `rules/rerender-dependencies.md`, `rules/rerender-split-combined-hooks.md`.

### Testing — test by text, avoid mocking components
- Assert what a user sees: `getByText`, `getByRole`, `getByLabelText`. Only fall back to `data-testid` for a genuinely nameless element (icon, skeleton).
- **Do not mock the component under test's children** unless you extracted them as a separate boundary. Mocking removes the integration signal the test exists to provide.
- When you *do* mock a child (because it's a known extraction boundary), assert that it renders — don't re-test the child's internal behaviour through the parent.
- Mock at network boundaries (API client, fetch, query hooks), not at React boundaries.
- Remove stale mocks when shape changes; dead mocks mask coupling.

### Layered responsibilities — data → hook → component
```
  component  ← consumes hook, renders JSX, handles interactions
     ↑
    hook     ← exposes domain-friendly interface, composes queries/mutations + local UI state
     ↑
  data layer ← one function per endpoint, owns fetch + schema validation + shape adaptation
     ↑
    API      ← external
```

- **Components never call `fetch` / `axios` / the data layer directly.** They consume hooks.
- **Hooks never call `fetch` directly.** They call the data layer via the query library.
- **The data layer is the anti-corruption boundary.** It validates responses (Zod or equivalent) and adapts API shape → domain shape. If the API changes, only the data layer changes.
- **Business logic does not live in `useEffect`** or in components. Extract to a pure function and test it in isolation.

---

## 2. Type & code hygiene

- Named exports only; no `default export`.
- Early returns over nested `if/else`.
- No magic numbers — name them as constants.
- No hardcoded colours — use theme tokens (Tailwind config or CSS vars).
- No `style={{}}` — use `className` with a merge util (`clsx` / `tailwind-merge` / `cn`) when conditional.
- No prop spreading (`<Foo {...props} />`) — pass explicitly so dependencies are visible.
- `isNil` / explicit nullish checks over `value !== null && value !== undefined`.
- `!!value?.length` for array existence (empty arrays are truthy).
- Don't pass generics to validated fetch helpers — let schemas infer the type.

---

## 3. Performance guardrails — defer to `vercel-react-best-practices`

When the task is performance-sensitive (slow page load, big bundle, janky re-renders, laggy input, server-component perf, hot-loop JS), invoke the installed `vercel-react-best-practices` skill directly rather than re-summarising here. It owns the full 70-rule set with per-rule `❌ incorrect` / `✅ correct` examples.

Triage table — if you see the symptom, open these rule files in `~/.claude/skills/vercel-react-best-practices/rules/`:

| Symptom                              | Rules to open first                                                                                     |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------- |
| Slow page loads, waterfalls          | `async-parallel.md`, `server-parallel-fetching.md`, `async-suspense-boundaries.md`                      |
| Big bundle                           | `bundle-barrel-imports.md`, `bundle-dynamic-imports.md`, `bundle-analyzable-paths.md`                   |
| Too many re-renders                  | `rerender-derived-state-no-effect.md`, `rerender-split-combined-hooks.md`, `rerender-no-inline-components.md` |
| Laggy input during expensive renders | `rerender-transitions.md`, `rerender-use-deferred-value.md`, `rendering-usetransition-loading.md`       |
| Server Components perf               | `server-cache-react.md`, `server-hoist-static-io.md`, `server-serialization.md`, `server-no-shared-module-state.md` |
| Hot loops / JS perf                  | `js-set-map-lookups.md`, `js-combine-iterations.md`, `js-early-exit.md`, `js-hoist-regexp.md`           |

Full index & expanded agent-facing version: `~/.claude/skills/vercel-react-best-practices/AGENTS.md`.

---

## 4. Pre-completion checklist

Before calling a frontend task done:

- [ ] Components are small, single-purpose, composable
- [ ] No `any`; no unsafe casts of `unknown` — narrowed with guards or schema parsing
- [ ] No `useState` / `useEffect` that could be replaced by DI, derivation, or a query
- [ ] Data flow respects layers: component → hook → data layer → API
- [ ] Business logic is in pure functions, not effects or components
- [ ] Tests assert by text / role; no component-under-test's children are mocked
- [ ] Named exports, `type` not `interface`, early returns, theme tokens, explicit props
- [ ] Type check, lint, and test all pass

---

## 5. Companion skill

- **`vercel-react-best-practices`** (installed at `~/.claude/skills/vercel-react-best-practices/`) — canonical performance rule set, 70 rules with per-rule code examples. Invoke when performance work is in scope; this skill owns hygiene/architecture principles, that skill owns perf.

## Invocation

```
/frontend-guardrails
```

Or: reference this skill whenever the user starts React / Next.js / TypeScript work. Surface the principles relevant to the task at hand — don't dump the whole checklist unless asked. For performance-specific work, pair with `vercel-react-best-practices`.
