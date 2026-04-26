# Vue Front Rebuild Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild the legacy single-file frontend as a Vue 3 + Vite app in `front/`.

**Architecture:** Keep the FastAPI backend as the source of `/api/*` and build a separate Vue frontend that proxies API calls during development. Preserve the existing dashboard, copilot chat, data preview, and ticket workflows while splitting the single HTML file into focused Vue components and composables.

**Tech Stack:** Vue 3, Vite, Chart.js, marked, lucide-vue-next, Vitest.

---

### Task 1: Frontend Project Skeleton

**Files:**
- Create: `front/package.json`
- Create: `front/index.html`
- Create: `front/vite.config.js`
- Create: `front/src/main.js`
- Create: `front/src/styles.css`

- [x] Create the Vite entry files and scripts.
- [x] Configure Vite dev proxy from `/api` to `http://127.0.0.1:8001`.
- [x] Move shared visual styling into `front/src/styles.css`.

### Task 2: Pure Logic And API Modules

**Files:**
- Create: `front/src/api/client.js`
- Create: `front/src/utils/agentActions.js`
- Create: `front/src/utils/agentActions.test.js`
- Create: `front/src/composables/useChatStream.js`
- Create: `front/src/composables/useTickets.js`

- [x] Add tests for `[CONFIRM_ACTION]` extraction and natural-language ticket fallback.
- [x] Implement API wrappers for `/api/chat`, `/api/scan-alerts`, and `/api/data-preview`.
- [x] Implement SSE parsing and streamed chat rendering.
- [x] Implement ticket state management.

### Task 3: Vue Components And Views

**Files:**
- Create: `front/src/App.vue`
- Create: `front/src/components/Sidebar.vue`
- Create: `front/src/components/DataPreviewModal.vue`
- Create: `front/src/components/ConfirmActionCard.vue`
- Create: `front/src/views/DashboardView.vue`
- Create: `front/src/views/CopilotView.vue`
- Create: `front/src/views/TicketsView.vue`

- [x] Split the old three-view HTML into dashboard, copilot, and ticket views.
- [x] Preserve dashboard KPI cards, charts, data preview, and alert scan.
- [x] Preserve copilot streamed chat, tool trace, quick asks, and confirmation cards.
- [x] Preserve ticket badge, ticket list, complete, and delete actions.

### Task 4: Docs And Verification

**Files:**
- Update: `README.md`
- Modify: `.gitignore`

- [x] Document backend and frontend startup commands.
- [x] Ignore frontend build artifacts and dependencies.
- [ ] Run `npm install`.
- [ ] Run `npm test`.
- [ ] Run `npm run build`.

Verification note: dependency installation was blocked by the current Windows sandbox approval path, so the final npm checks must be run manually in the user's shell.
