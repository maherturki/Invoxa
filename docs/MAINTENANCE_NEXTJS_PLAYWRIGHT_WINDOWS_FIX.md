# Next.js Metadata and Windows Playwright Startup Fix

## Summary

This maintenance change addresses Next.js route-data prerender warnings and a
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

The localized layout's route-parameter access remains inside its existing
React Suspense boundary, so it does not block the static shell.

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

### Root redirect and instant validation

The root page intentionally calls `redirect("/en")`. Next.js documents that
`redirect()` throws the `NEXT_REDIRECT` control-flow signal to terminate
rendering; it is not an application failure. The `/` request still returns
the expected 307 and `/en` renders. The development diagnostic came from
Cache Components trying to validate an instant UI for this redirect-only
segment, which has no UI to render.

The root page now exports `instant = false`, the Next.js 16 route-segment
setting for a route that is allowed to block. This opts only `/` out of instant
navigation validation; it does not disable prerendering, Cache Components, or
Partial Prefetching for the app. A `next.config.ts` redirect was considered:
Next config redirects also return 307 when temporary, but run before the
filesystem and automatically forward query parameters. The existing
`redirect("/en")` drops query parameters, so replacing it would change current
behavior and make the page unreachable. Keeping the page and declaring its
actual non-instant behavior is the narrower compatible fix.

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
  hreflang targets. The root redirect continued to return 307 `/en`, with no
  instant-validation diagnostic after the explicit `instant = false` route
  setting.
- The locale switcher navigated between localized URLs. In the browser check,
  however, the client-side switch retained English text after the URL changed;
  that pre-existing behavior is outside the root-redirect change and no locale
  switcher code was modified.
- A browser-driven integration check followed `/` to `/en`, uploaded the
  official UBL EN 16931 example, and received a successful conversion response
  with invoice number `12115118`. PDF generation returned `200`, displayed
  the PDF preview, and downloaded a nonempty `invoice-en.pdf`.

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
- The same browser-driven integration check confirmed the PDF renderer had no
  open browser contexts after rendering and that FastAPI shutdown closed the
  managed browser and Playwright instance.
- The official UBL EN 16931 example fixture was submitted through the
  conversion API. Parsing and validation completed with
  `valid_with_warnings`. The existing Chromium renderer returned a nonempty,
  valid four-page PDF; the rendering context was closed after use. An
  injected rendering failure returned HTTP `503`, not a successful conversion.
- FastAPI shutdown closed both the managed browser and Playwright instance.

## Remaining limitations

Windows development reload remains unsupported by design. Start with
`python run_dev.py` and restart manually. Repository-wide Ruff format checking
remains blocked by the four unrelated pre-existing formatting issues listed
above. Client-side locale switching changes the URL but retained English text
in the browser check; this pre-existing localization issue was not changed by
the root redirect fix.
