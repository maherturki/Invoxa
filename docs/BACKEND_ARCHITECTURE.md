# Backend Architecture

The backend is a modular FastAPI package.

- `api`: HTTP routes and schemas.
- `core`: configuration, exceptions, and logging.
- `detection`: syntax, country, and profile detection.
- `formats`: syntax format adapters.
- `profiles`: country and specification implementations.
- `normalization`: source-preserving invoice models and mappings.
- `validation`: XSD, Schematron, and business validation.
- `rendering`: templates, styles, fonts, translations, and PDF generation.
- `services`: orchestration.
- `security`: upload and temporary processing safeguards.
- `storage`: temporary lifecycle only.

No service may introduce persistent invoice storage or a database for implementation convenience.

## Implemented processing

- Detection and parser adapters for UBL, CII and FatturaPA.
- Versioned format registry with explicit implementation status.
- Local cryptographically random temporary conversion sessions.
- Session expiry and abandoned-session cleanup.
- Jinja2 HTML templates rendered to PDF by a managed Playwright Chromium process.
- Independent presentation-language labels; source invoice values remain data.
- FastAPI conversion, PDF and session deletion endpoints.

The application lifespan owns the browser process. Render jobs use isolated
contexts, blocked network requests, a bounded concurrency semaphore, and a
timeout. See [PDF rendering](PDF_RENDERING.md) for runtime and security details.
