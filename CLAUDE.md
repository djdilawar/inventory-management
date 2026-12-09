# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Factory Inventory Management System Demo with GitHub integration - Full-stack application with Vue 3 frontend, Python FastAPI backend, and in-memory mock data (no database).

> ⚠️ **This repository and any fork you create are PUBLIC.** Do not commit credentials, internal hostnames, or private registry URLs. `client/.npmrc` pins the public npm registry and `client/package-lock.json` is gitignored to prevent locally-configured registries from leaking into commits — leave both in place.

## Critical Tool Usage Rules

### Subagents
Use the Task tool with these specialized subagents for appropriate tasks:

- **vue-expert**: Use for Vue 3 frontend features, UI components, styling, and client-side functionality
  - Examples: Creating components, fixing reactivity issues, performance optimization, complex state management
  - **MANDATORY RULE: ANY time you need to create or significantly modify a .vue file, you MUST delegate to vue-expert**
- **code-reviewer**: Use after writing significant code to review quality and best practices
- **Explore**: Use for understanding codebase structure, searching for patterns, or answering questions about how components work
- **general-purpose**: Use for complex multi-step tasks or when other agents don't fit

### Skills
- **backend-api-test** skill: Use when writing or modifying tests in `tests/backend` directory with pytest and FastAPI TestClient

### MCP Tools
- **ALWAYS use GitHub MCP tools** (`mcp__github__*`) for ALL GitHub operations
  - Exception: Local branches only - use `git checkout -b` instead of `mcp__github__create_branch`
- **ALWAYS use Playwright MCP tools** (`mcp__playwright__*`) for browser testing
  - Test against: `http://localhost:3000` (frontend), `http://localhost:8001` (API)

## Release Standards
- All changes need test evidence before merging
- No direct commits to `main`
- Every PR must include a one-line business impact summary

## Stack
- **Frontend**: Vue 3 + Composition API + Vite (port 3000)
- **Backend**: Python FastAPI (port 8001)
- **Data**: JSON files in `server/data/` loaded via `server/mock_data.py`

## Commands

```bash
# Backend (http://localhost:8001, OpenAPI docs at /docs)
cd server && uv sync && uv run python main.py

# Frontend (http://localhost:3000)
cd client && npm install && npm run dev
cd client && npm run build          # production build -> client/dist/
cd client && npm run lint           # ESLint (eslint.config.js); npm run lint:fix to autofix
cd client && npm run typecheck      # vue-tsc over .js and .vue (jsconfig.json, checkJs, non-strict)
cd server && uv run ruff check . ../tests   # lint server + tests (config in server/pyproject.toml)
cd server && uv run mypy            # type check main.py, mock_data.py

# Backend tests: tests/ has no pyproject.toml, so borrow the server's env
cd tests && uv run --project ../server pytest
cd tests && uv run --project ../server pytest backend/test_inventory.py::TestInventoryEndpoints::test_get_all_inventory
```

- Plain `uv run pytest` inside `tests/` (as `tests/README.md` says) fails with "program not found"; always pass `--project ../server`.
- Lint and type checks must pass before a PR: `npm run lint`, `npm run typecheck` (client) and `uv run ruff check . ../tests`, `uv run mypy` (server). No formatter or frontend test runner is configured, so ESLint's formatting rules are off.
- Ruff ignores UP006/UP035/UP045 on purpose: keep `typing.Optional`/`List` annotations, the style `server/CLAUDE.md` documents.
- `scripts/start.sh` / `stop.sh` are macOS/Linux only; on Windows run the two servers separately.
- Vite binds to IPv6 `localhost` only: use `http://localhost:3000`, not `127.0.0.1:3000`.

## Architecture

**Backend** is a single file, `server/main.py`. `mock_data.py` loads every `server/data/*.json` once at import into module-level lists; endpoints filter those lists in memory and validate through Pydantic `response_model`s. Nothing persists. Shared helpers: `apply_filters()` (warehouse exact match; category/status case-insensitive; `'all'` = no filter) and `filter_by_month()` (`YYYY-MM` substring match on `order_date`, or `Q1-2025`..`Q4-2025` via `QUARTER_MAP`, which is hardcoded to 2025).

**Frontend**: routes are declared in `client/src/main.js`. State lives in module-level refs inside composables, so every component shares one instance:
- `useFilters` - the 4 global filters; `getCurrentFilters()` maps them to API params (`selectedLocation` -> `warehouse`, `selectedPeriod` -> `month`)
- `useI18n` - `t('a.b.c')` lookups over `client/src/locales/{en,ja}.js` with English fallback; the locale is persisted in localStorage and also drives currency (ja -> JPY)
- `useAuth` - a hardcoded mock user (there is no real auth)

All HTTP goes through `client/src/api.js`, which hardcodes `http://localhost:8001/api` and drops `'all'` params. When adding UI text, add keys to both locale files.

**Filter Flow**: 4 filters (Time Period, Warehouse, Category, Order Status) are applied server-side via query params, but not every endpoint honors all of them (see below).
**Data Flow**: Vue filters → `client/src/api.js` → FastAPI → In-memory filtering → Pydantic validation → Computed properties
**Reactivity**: Raw data in refs (`allOrders`, `inventoryItems`), derived data in computed properties

## API Endpoints
- `GET /api/inventory`, `/api/inventory/{id}` - Filters: warehouse, category
- `GET /api/orders`, `/api/orders/{id}` - Filters: warehouse, category, status, month
- `GET /api/dashboard/summary` - All filters (but `total_backlog_items` is always unfiltered)
- `GET /api/demand`, `/api/backlog` - No filters; backlog adds `has_purchase_order` computed from `purchase_orders.json`
- `GET /api/spending/*` - Summary, monthly, categories, transactions (no filters)
- `GET /api/reports/quarterly`, `/api/reports/monthly-trends` - Filters: warehouse, category, status (no month: trends always span all months)

## Known Gaps
- `api.js` calls `POST /api/purchase-orders` and `GET /api/purchase-orders/{backlogItemId}`, and `Dashboard.vue` uses them, but the server does not implement them yet (the `CreatePurchaseOrderRequest` model exists but is unused).
- `api.js` calls `GET/POST /api/tasks` and `DELETE/PATCH /api/tasks/{id}` (`App.vue` loads tasks on mount), but the server has no task routes, so every page logs a 404.
- `tests/README.md` lists `test_orders.py` and 51 tests; that file is missing, and the suite actually runs 61 tests.

## Common Issues
1. Use unique keys in v-for (not `index`) - use `sku`, `month`, etc.
2. Validate dates before `.getMonth()` calls
3. Update Pydantic models when changing JSON data structure
4. Inventory filters don't support month (no time dimension)
5. Revenue goals: $800K/month single, $9.6M YTD all months

## File Locations
- Views: `client/src/views/*.vue`
- API Client: `client/src/api.js`
- Backend: `server/main.py`, `server/mock_data.py`
- Data: `server/data/*.json`
- Styles: `client/src/App.vue`

## Design System
- Colors: Slate/gray (#0f172a, #64748b, #e2e8f0)
- Status: green/blue/yellow/red
- Charts: Custom SVG, CSS Grid for layouts
- No emojis in UI
