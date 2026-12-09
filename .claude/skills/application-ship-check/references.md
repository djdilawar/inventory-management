# Project map for application-ship-check

The project-specific half of the skill. `SKILL.md` is generic; this file tells it where things live in **this** app. When you reuse the skill in another project, rewrite this file (see "Adapting to a new app" at the end).

**Current app:** Factory Inventory Management System, a Vue 3 + Vite frontend (port 3000) and a FastAPI backend (port 8001) with in-memory JSON data. Paths are relative to the repo root.

## Entry files

| Area | File | Why it matters for the review |
|---|---|---|
| Project rules | `CLAUDE.md`, `client/CLAUDE.md`, `server/CLAUDE.md` | Release standards, design system, conventions |
| Client bootstrap and routes | `client/src/main.js` | Every page must be routed here |
| App shell | `client/src/App.vue` | Global layout, nav, shared styles, tasks |
| API client | `client/src/api.js` | Client side of every API contract |
| Pages | `client/src/views/*.vue` | UI consistency between pages |
| Shared components | `client/src/components/*.vue` | Reuse before creating new UI |
| Global state | `client/src/composables/useFilters.js`, `useI18n.js`, `useAuth.js` | Module-level singletons, so changes reach every page |
| Translations | `client/src/locales/en.js`, `client/src/locales/ja.js` | Locale key parity |
| Formatting | `client/src/utils/currency.js` | Locale-aware currency |
| Server app and routes | `server/main.py` | Routes, filters, Pydantic models, CORS |
| Data loading | `server/mock_data.py`, `server/data/*.json` | Data shape behind every response model |
| Tests | `tests/backend/`, `tests/backend/conftest.py` | Existing coverage and fixtures |

## Commands

```bash
# Backend tests (tests/ has no pyproject.toml, so use the server's env)
cd tests && uv run --project ../server pytest

# Translation key parity: prints keys missing from either locale
cd client && node --input-type=module -e "
const flat=(o,p='')=>Object.entries(o).flatMap(([k,v])=>v&&typeof v==='object'?flat(v,p+k+'.'):[p+k]);
const en=new Set(flat((await import('./src/locales/en.js')).default));
const ja=new Set(flat((await import('./src/locales/ja.js')).default));
console.log('missing in ja:',[...en].filter(k=>!ja.has(k)));
console.log('missing in en:',[...ja].filter(k=>!en.has(k)).filter(k=>!/^(productNames|customerNames)\./.test(k)));"

# Run the app for visual checks
cd server && uv run python main.py      # http://localhost:8001 (docs at /docs)
cd client && npm run dev                # http://localhost:3000
```

## App-specific notes

- **Translations:** `ja.js` intentionally has extra `productNames.*` and `customerNames.*` keys that translate data values. English shows the raw data names, so these keys are not parity errors and the command above filters them out.
- **Auth:** `useAuth.js` is a hardcoded mock user and the server has no auth. Do not present any auth-looking change as real security.
- **PII:** the mock user (email, phone) lives in `useAuth.js`, and customer names live in `server/data/orders.json`. The repo and its forks are **public**.
- **Release rules (root `CLAUDE.md`):** test evidence before merging, no direct commits to `main`, and a one-line business impact summary on every PR.
- **Design system:** slate/gray palette, green/blue/yellow/red for status, custom SVG charts, no emojis in the UI.
- **Known contract gaps:**
  - The client calls `/api/tasks` and `/api/purchase-orders`, but the server does not implement them.
  - `Dashboard.vue` renders a `PurchaseOrderModal` that does not exist.
  - `Reports.vue` calls axios directly instead of going through `api.js`.
  - `Backlog.vue` has no route.

  Report these as pre-existing unless the change touches them.
- **Time:** quarter filters and reports are hardcoded to 2025 (`QUARTER_MAP` in `server/main.py`).
- **Architecture overview:** `docs/architecture.html`.

## Adapting to a new app

Replace the sections above with the equivalents for the new project:

1. **Entry files.** Look for the client bootstrap (`main.*`, `index.*`, `app/layout.*`), the router config, the API client or fetch wrapper, the server entry and route modules, schema or models, and the test config (`pytest.ini`, `jest`/`vitest` config, `package.json` scripts).
2. **Translations.** Glob for `locales/`, `i18n/`, `messages/`, `*.po`, and `*.json` files named by language. Write a parity command for that format.
3. **Commands.** Take test, lint, and run commands from `README`, `CLAUDE.md`, `package.json`, `pyproject.toml`, or `Makefile`, and run each once to confirm it works.
4. **Notes.** Record the auth model, where PII lives, release rules, the design system, and any known gaps, so the review can tell new problems from old ones.
