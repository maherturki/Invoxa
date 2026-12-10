# Next.js Metadata and Windows Playwright Startup Fix

## Summary

This maintenance change addresses the Next.js metadata prerender warning and a
Windows-only FastAPI startup failure when Playwright starts its managed
Chromium renderer. It does not change invoice parsing, validation, supported
formats, or production deployment.

## Confirmed causes and fixes

### Next.js metadata prerendering

The localized layout awaited `params.locale` in `generateMetadata()`. Its title
and description were the same for every locale, but the `alternates.languages`
field was assembled from that request's locale. With Next.js 16.5.1, Cache
Components, and Partial Prefetching, reading URL-derived route data in this
metadata function produced the warning `Next.js encountered URL data in generateMetadata().`

The localized layout now exports static metadata. The title and description are
unchanged, and `alternates.languages` statically lists the five existing locale
paths (`en`, `fr`, `de`, `it`, and `nl`). `generateStaticParams`, locale
routing, Cache Components, and Partial Prefetching remain enabled. The root
route continues to redirect to `/en`.

### Windows Playwright subprocess startup

The failure was not caused by Python 3.13 incompatibility. On the inspected
Windows environment, Python 3.13.17's default event-loop policy is
`WindowsProactorEventLoopPolicy`. Uvicorn 0.56.0's asyncio loop factory selects
`ProactorEventLoop` without subprocess mode, but selects
`_WindowsSelectorEventLoop` when reload or multiple workers enable subprocess
mode. Windows Selector loops do not implement asynchronous subprocess
creation, which Playwright needs to start its driver. The reported
`NotImplementedError` occurred in `asyncio.create_subprocess_exec()` while
`await async_playwright().start()` was launching that driver.

The former documented `uvicorn ... --reload` command therefore selected an
incompatible loop. The new `backend/run_dev.py` launcher explicitly installs
the Proactor policy before calling Uvicorn and runs one local development
server without reload. The renderer checks the active loop before starting
Playwright and reports its fully qualified class plus the supported launch
command if it is incompatible. The asynchronous renderer, managed Chromium
lifecycle, isolated contexts, concurrency limits, timeouts, and cleanup remain
unchanged.

### Windows development startup

From PowerShell:

```powershell
cd backend
.venv\Scripts\Activate.ps1
python run_dev.py
```

Windows Uvicorn reload mode is not supported for this Playwright-backed
development server. Restart the command manually after backend code changes.
The launcher is Windows-only. Linux production remains on the existing
Dockerfile command (`uvicorn app.main:app ...`) and has no global event-loop
policy change.

## Verification

Environment: Windows, Python 3.13.17, Uvicorn 0.56.0, FastAPI 0.165.2,
Playwright 1.65.3, and Next.js 16.5.1 with Turbopack, Cache Components, and
Partial Prefetching.

### Frontend

- `npm.cmd run lint` passed.
- `npm.cmd test` passed: 2 files, 4 tests.
- `npm.cmd run build` passed. Static generation completed for all five locales;
  no metadata or other prerender errors were emitted.
- The running local development server returned the expected `307 /en` for
  `/`, and `200` for `/en`, `/fr`, `/de`, `/it`, and `/nl`. Each localized
  response contained the unchanged title and description plus all five
  hreflang targets. Its development log contained no blocking-route or
  URL-dependent metadata warning.
- A second development server could not be started because a Next.js
  development process was already holding the workspace `.next` lock. That
  existing process was left running and was used for the development route
  checks above.

### Backend

- `pytest`: 78 passed, with one pre-existing Starlette deprecation warning
  about `httpx` integration.
- `ruff check .` passed. Ruff formatting checks pass for every changed Python
  file. The repository-wide `ruff format --check .` reports four unrelated,
  pre-existing files requiring formatting:
  `app/detection/detector.py`, `app/validation/service.py`,
  `scripts/diagnose_nlcius_saxon.py`, and `tests/unit/test_validation.py`.
- `pip check` reported no broken requirements.
- A live Uvicorn server was started with the no-reload asyncio loop factory.
  It used `asyncio.windows_events.ProactorEventLoop`; `/health` returned `200`.
- The official UBL EN 16931 example fixture was submitted through the
  conversion API. Parsing and validation completed with
  `valid_with_warnings`. The existing Chromium renderer returned a nonempty,
  valid four-page PDF; the rendering context was closed after use. An
  injected rendering failure returned HTTP `503`, not a successful conversion.
- FastAPI shutdown closed both the managed browser and Playwright instance.

## Remaining limitations

Windows development reload remains unsupported by design. Start with
`python run_dev.py` and restart manually. The workspace already had a local
Next.js development server, so a second instance could not be launched; the
active server and production build were both verified instead. Repository-wide
Ruff format checking remains blocked by the four unrelated pre-existing
formatting issues listed above.
