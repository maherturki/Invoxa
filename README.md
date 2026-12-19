# INVOXA

INVOXA, by OPTIFLOW, converts supported electronic invoice XML and hybrid PDF
documents into readable PDFs. Its tagline is: **"Make every electronic invoice readable."**

## What INVOXA does

- Detect and parse supported invoice structures.
- Normalize invoice parties, lines, taxes, totals, payments, references and
  unmapped source values.
- Render normalized invoice data as a browser-ready ordinary PDF.
- Inspect hybrid PDF documents for supported XML attachments.
- Report parsing and validation capabilities separately.

INVOXA does not modify the source invoice, establish legal or authority
acceptance, or claim national e-invoice compliance. Detection and parsing do
not imply standards conformance.

## Supported capability levels

The implementation distinguishes the following states:

- **Supported:** implemented detection, parsing and documented tests.
- **Partially supported:** detection or parsing exists, while required national
  validation stages remain incomplete or unavailable.
- **Detected but unsupported:** source evidence is recognized but no national
  rules or dedicated parser stages are claimed.
- **Validation unsupported or blocked:** required official artifacts or
  validation stages are unavailable or not redistributable.

Generic UBL 2.x and UN/CEFACT CII 16B parsing, selected EN 16931 stages, FatturaPA
v1.2 parsing, ebInterface 6.1 parsing, KSeF FA(3) parsing, ISDOC 6.0.2 parsing,
e-SLOG 2.0 parsing and selected hybrid PDF attachment extraction are documented
in [Supported Formats](docs/product/SUPPORTED_FORMATS.md).

Peppol, XRechnung, Factur-X/ZUGFeRD, FatturaPA national, ebInterface national,
Facturae national and other national profile validation remain unsupported or
availability-gated unless explicitly documented otherwise.

## Processing workflow

1. The frontend sends an XML or PDF file to the FastAPI backend.
2. The backend identifies the syntax and, where recognized, resolves a profile.
3. Format-specific parsers normalize invoice fields.
4. Validation stages run independently and report implemented, partial,
   unsupported or blocked states.
5. The PDF pipeline renders normalized values through a controlled template and
   Playwright Chromium.
6. Temporary session files expire and are cleaned up.

## Technology stack

- Frontend: Next.js App Router, TypeScript, Tailwind CSS.
- Backend: Python 3.13, FastAPI, Jinja2 and lxml.
- PDF rendering: Playwright Chromium.
- Tests: pytest, Ruff, Vitest and Playwright.
- No application database, cloud invoice storage, account system or external
  document-processing API is implemented.

## Architecture and security

- [System Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
- [Backend Architecture](docs/architecture/BACKEND_ARCHITECTURE.md)
- [Frontend Architecture](docs/architecture/FRONTEND_ARCHITECTURE.md)
- [PDF Rendering](docs/architecture/PDF_RENDERING.md)
- [Security Requirements](docs/security/SECURITY_REQUIREMENTS.md)
- [Privacy and Data Handling](docs/security/PRIVACY_POLICY_REQUIREMENTS.md)

Uploads are treated as untrusted. XML external entities and DTDs are disabled,
file signatures and sizes are checked, temporary sessions are isolated and
sensitive processing responses are not cached. The repository does not claim
independent GDPR certification or authority acceptance.

## Repository structure

- `frontend/`: Next.js App Router frontend.
- `backend/`: FastAPI API, parsers, temporary sessions and PDF rendering.
- `docs/`: current product, architecture, validation, security and operations
  documentation.
- `docs/archive/`: historical implementation reports and superseded audits.

## Local prerequisites

- Node.js and npm.
- Python 3.13.
- Windows PowerShell or a compatible shell.
- Playwright Chromium for backend PDF rendering.

## Frontend development

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`. Set `NEXT_PUBLIC_API_BASE_URL` when the backend
is not available at `http://localhost:8000`.

```powershell
npm run lint
npm test
npm run build
```

## Backend development

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m playwright install chromium
Copy-Item .env.example .env
python run_dev.py
```

The API health check is `http://127.0.0.1:8000/health`. On Windows, use
`python run_dev.py` instead of Uvicorn reload mode because Playwright's
asynchronous subprocess requires a compatible event loop. Restart the launcher
after backend code changes.

```powershell
pytest
ruff check .
ruff format --check .
```

## Production configuration

Build and run the supplied backend image from the repository root:

```powershell
docker build -t invoxa-backend ./backend
docker run --rm -p 8000:8000 invoxa-backend
```

Terminate TLS at a trusted proxy, set exact CORS origins, apply upload and
request limits, and keep one application worker per container. Session storage
is process-local and must not be mounted across persistent workers. Configuration
details are documented in the [Staging Deployment Runbook](docs/deployment/STAGING_DEPLOYMENT_RUNBOOK.md).

## PDF and PDF/A-3

Ordinary PDF generation renders normalized source values through a controlled
HTML template. It is not a standards-conformance result.

PDF/A-3 output embeds the original XML and includes PDF/A metadata, an output
intent and associated-file metadata. Independent veraPDF verification is only
supported when explicitly configured. PDF/A-3 attachment support is separate
from Factur-X/ZUGFeRD profile conformance or XML/PDF equivalence.

See [PDF Rendering](docs/architecture/PDF_RENDERING.md) and
[Validation Limitations](docs/validation/VALIDATION_LIMITATIONS.md).

## Testing

Run backend tests from `backend/` with `pytest`, `ruff check .` and
`ruff format --check .`. Run frontend checks from `frontend/` with
`npm run lint`, `npm test` and `npm run build`.

See [Testing Strategy](docs/development/TESTING_STRATEGY.md).

## Documentation

The [Documentation Index](docs/README.md) groups current product, architecture,
development, validation, security and deployment guidance.

The current release position is the
[Pre-Production Release Audit](docs/release/INVOXA_PRE_PRODUCTION_RELEASE_AUDIT.md).
The [Complete European Coverage and Release Report](docs/release/INVOXA_COMPLETE_EUROPEAN_COVERAGE_AND_RELEASE_REPORT.md)
records the latest verified implementation and limitations.
