# Testing Strategy

- Backend unit tests for health and isolated modules.
- Integration tests for request and temporary-processing lifecycles.
- Security tests for XML controls, traversal, upload limits, and cache behavior.
- Frontend lint, type, build, and focused component tests.
- Format conformance tests using official specifications and fixtures in later phases.

Frontend and backend test suites must remain runnable independently.

## Current coverage

Backend tests cover health, conversion parsing, Jinja escaping, real Chromium
PDF output, language labels, Unicode, pagination, concurrency, timeout handling,
and temporary-session cleanup. The browser test suite requires Playwright's
Chromium binary (`python -m playwright install chromium`). Frontend tests cover
the conversion workflow, PDF preview/download, and object-URL cleanup.
Additional official-fixture conformance tests require redistributable official
artifacts.

Run backend checks from `backend/`: `pytest`, `ruff check .`, and
`ruff format --check .`. Run frontend checks from `frontend/`: `npm run lint`,
`npm test`, and `npm run build`.
