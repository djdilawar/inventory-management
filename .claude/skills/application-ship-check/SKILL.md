---
name: application-ship-check
description: Ship-readiness review to run before any change is called done, ready, or ready for a PR. Covers scope and risk, UI consistency across pages and translations, API contracts and error handling, security-sensitive areas (auth, PII, secrets), and concrete test ideas, and ends with a Ship / Ship with follow-ups / Not ready verdict. Use when finishing a feature or fix, before committing or opening a PR, or when the user asks "is this ready?", "can we ship this?", or for a pre-merge check. Works on any web or API app.
---

# Application Ship Check

A structured review of a finished change, done before anyone calls it done. Its goal is a verdict backed by evidence, not a reassurance. Report what you checked, what you found, and what you could not check.

## Before you start

1. **Load the project map.** Read `references.md` in this folder for the app's entry files, locale files, API layer, and test commands. If it does not describe the current app (for example after the skill was copied from another project), work out the same facts from the repo (see "Adapting to a new app" in `references.md`) and say so in the report.
2. **Read the project rules.** Read the root `CLAUDE.md` and any nested ones next to the changed files. Release rules there, such as required test evidence or protected branches, become checks in this review.
3. **Collect the change.** Review the full set of changes, not only the last edit:
   ```bash
   git status --short
   BASE=$(git merge-base HEAD origin/main 2>/dev/null || git merge-base HEAD main)
   git diff --stat "$BASE"...HEAD      # committed on this branch
   git diff --stat                     # uncommitted
   git diff "$BASE"...HEAD; git diff   # the content
   ```
   If the default branch is not `main`, use `git symbolic-ref refs/remotes/origin/HEAD` to find it. Include untracked files from `git status`.

Run the five checks in order. For each one, read the code the change touches and the code that calls it. Do not stop at the diff lines.

## 1. Scope and risk

- Summarize the change in one sentence, plus a one-line **business impact** (who notices, and what improves or could break for them).
- List every changed file and group the files by layer: UI, client state, API client, server route, data or schema, config, build, tests, docs.
- Flag anything outside the stated goal: drive-by refactors, formatting churn, dependency bumps, lockfile changes, deleted code.
- Find the blast radius. For each changed function, component, endpoint, or data field, search for its callers and consumers (`grep` or `Grep` for the name), and note shared modules whose change reaches many pages.
- Rate the risk **Low / Medium / High** with one line of reasoning. Raise it for shared state, data shape changes, auth, money or quantities, anything that is hard to reverse, and anything with no tests.
- Check branch hygiene: work should not be committed directly to the default branch, and the branch should be up to date with its base.

## 2. UI consistency across pages

- **Shared patterns.** Compare changed screens against one or two sibling pages: layout, spacing, headings, buttons, tables, modals, empty states, loading states, and error states. New UI should reuse existing components and styles instead of near-copies.
- **Design rules.** Apply any design system in `CLAUDE.md` (palette, status colors, chart approach, banned elements such as emojis).
- **Translations.** If the app is localized:
  - Every user-visible string in changed UI goes through the translation function. Search changed templates for hardcoded text.
  - Every new key exists in every locale file, at the same path. Run the key-parity check from `references.md` if there is one.
  - Locale-sensitive values (currency, numbers, dates, pluralization) use the shared formatters, not inline formatting.
  - Long translations (German, Japanese, and similar) will not break fixed-width layouts.
- **Shared state.** If global state such as filters, locale, user, or theme changed, check every page that reads it, not only the page you edited.
- **Navigation.** New pages are routed and linked, and removed pages have no dead links.
- **Accessibility basics.** Labels on inputs, alt text, keyboard-reachable controls, and visible focus.

If the app is running, open the affected pages and look. Otherwise say that the visual check was done from code only.

## 3. API contracts and error handling

- **Contract match.** For every endpoint the change adds, edits, or calls, line up the server route (method, path, params, request and response model) with the client call (URL, method, params, and the fields read from the response). Flag:
  - client calls to routes that do not exist
  - params the server ignores
  - fields the client reads that the server does not send
  - a response model that drops new data fields
- **Backward compatibility.** Renamed or removed fields, changed types, and changed status codes break existing callers. List each one and its callers.
- **Validation.** Inputs are validated at the boundary: types, required fields, ranges, enum values, and ID formats. Bad input returns a 4xx with a clear message, never a 500.
- **Error paths.** Not-found, empty results, and upstream failures are handled on the server and shown on the client. Watch for `catch` blocks that only log, because they make failures silent for users. Check loading and error states for each new request.
- **Edge cases.** Empty lists, zero values, null or missing optional fields, large result sets, duplicate submits, and concurrent edits.
- **Hardcoded environment values.** Base URLs, ports, and hosts should come from configuration where the app supports it.

## 4. Security-sensitive areas

Treat these as blocking when they apply:

- **Authentication and authorization.** New endpoints and pages enforce the same auth as their neighbors. Object access checks ownership (no IDOR). Mock or stub auth is never presented as real.
- **PII and sensitive data.** Names, emails, phone numbers, addresses, payment data, and IDs are not logged, not exposed in URLs, not returned beyond what the UI needs, and not stored client-side (localStorage) without a reason.
- **Secrets.** There are no keys, tokens, passwords, internal hostnames, or private registry URLs in code, config, fixtures, or commit history for this change. Check `.env*`, config files, and test data. A public repo makes this critical.
- **Injection and output safety.** User input reaches queries, shell, file paths, or HTML only through safe APIs (parameterized queries, no `eval`, no `v-html` / `dangerouslySetInnerHTML` / `innerHTML` with user data).
- **Transport and CORS.** Wildcard CORS together with credentials, new public endpoints, and permissive headers get flagged unless the app is explicitly a local demo.
- **Dependencies.** New packages are well known and pinned to sensible ranges. Run the ecosystem audit if it is cheap (`npm audit`, `pip-audit`).

If the project has a dedicated security agent or skill, mention that it can be used for a deeper pass.

## 5. Concrete test ideas, and evidence

- **Run what exists.** Run the project's test command from `references.md` and report pass and fail counts with the command used. A change is not ready without test evidence. If tests could not run, say why.
- **Map coverage.** For each behavior the change adds or alters, name the test that covers it, or write "none".
- **Propose specific tests** for the gaps. Each one names the file, the input, and the expected result, for example "`GET /api/orders?status=Shipped&month=Q3-2025` returns only Shipped orders dated Jul to Sep". Cover the happy path, the edge cases from check 3, the error paths, a translation-parity check if UI text changed, and a manual browser check for visual changes.
- If the project has a test-writing skill for the relevant directory, follow its conventions when suggesting or writing tests.

## Verdict and report

Finish with exactly this structure:

```
## Ship check: <one-line change summary>
Business impact: <one line>
Risk: Low | Medium | High - <reason>
Verdict: Ship | Ship with follow-ups | Not ready

### Blocking (must fix before merge)
- [area] finding - file:line - suggested fix

### Follow-ups (safe to merge, track separately)
- [area] finding - file:line

### Checked and fine
- one line per area with nothing to report

### Test evidence
- command, result (e.g. 40 passed, 0 failed)
- proposed tests: ...

### Not checked
- anything skipped and why (e.g. app not running, no locale files)
```

Verdict rules:
- **Not ready**: any security finding, a broken API contract, failing tests, no test evidence, or a user-facing string missing from a locale.
- **Ship with follow-ups**: only non-blocking issues remain, such as pre-existing problems or minor UI polish.
- **Ship**: nothing found, and test evidence is attached.

Keep pre-existing problems you notice separate from problems this change introduces. Do not fix things during the review unless the user asks; list them instead.
