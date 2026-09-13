# Phase 01: Frontend Setup and Reproducibility

**Track:** M3 — Frontend / Dashboard
**Depends on:** None (foundational phase)
**Unblocks:** All subsequent M3 phases

---

## Purpose

Initialize the React 18+ SPA development environment with Vite, TailwindCSS, and a typed mock API harness enabling M3 to develop all views without waiting for M4's live backend.

---

## Tasks

- [ ] 1.1: Initialize project: `npm create vite@latest` with React + TypeScript.
- [ ] 1.2: Install and configure TailwindCSS, PostCSS, Autoprefixer.
- [ ] 1.3: Install core packages: `react-router-dom`, `axios`, `lucide-react`.
- [ ] 1.4: Create `mockApi.ts` with typed mock data for violations, cameras, users.
- [ ] 1.5: Configure environment variable: `VITE_USE_MOCK=true` / `false`.
- [ ] 1.6: Scaffold directory structure (`components/`, `pages/`, `hooks/`, `services/`, `types/`).
- [ ] 1.7: Verify `npm run dev` serves the app with hot reload.

---

## Acceptance Criteria

- [ ] `npm run dev` starts without errors.
- [ ] `mockApi.ts` returns typed mock data for all core endpoints.
- [ ] Environment toggle switches between mock and live API.
- [ ] TypeScript strict mode enabled with zero compilation errors.

---

## Done When

Any team member can `npm install && npm run dev` and see the running app with mock data.
