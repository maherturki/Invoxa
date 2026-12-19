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

- Namespace- and identifier-based detection with parser adapters for UBL, CII,
  FatturaPA v1.2 (FPR12/FPA12 markers), and ebInterface 6.1.
- Typed capability and validation-level reporting. Generic syntax parsing is
  distinct from profile recognition and no current adapter performs official
  XSD, Schematron, CIUS, or code-list validation.
- Parent-scoped parser paths, `Decimal` monetary values, and selected
  unmapped-source fields. The original upload remains in its temporary session
  for the configured TTL.
- Local cryptographically random temporary conversion sessions.
- Session expiry and abandoned-session cleanup.
- Jinja2 HTML templates rendered to PDF by a managed Playwright Chromium process.
- Independent presentation-language labels; source invoice values remain data.
- FastAPI conversion, PDF and session deletion endpoints.
- Generic EN 16931 UBL XSD and 1.3.17 UBL/CII precompiled Schematron
  validation, with CII XSD and national/profile stages reported explicitly.

The adapters do not rewrite source descriptions or translate invoice content.
Profile identifiers can be recognized without claiming that the associated
profile rules are implemented; consult [supported formats](../product/SUPPORTED_FORMATS.md)
for exact coverage and limitations.

The application lifespan owns the browser process. Render jobs use isolated
contexts, blocked network requests, a bounded concurrency semaphore, and a
timeout. See [PDF rendering](PDF_RENDERING.md) for runtime and security details.
