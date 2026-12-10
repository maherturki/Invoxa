# INVOXA

INVOXA, by OPTIFLOW, converts supported electronic invoices into readable PDFs.
Its tagline is: **"Make every electronic invoice readable."**

## Repository structure

- `frontend/`: Next.js App Router, TypeScript, Tailwind CSS, localized workflow.
- `backend/`: FastAPI API, invoice parsers, temporary sessions, and PDF rendering.
- `docs/`: Product, architecture, security, rendering, testing, and roadmap docs.

## Prerequisites

- Node.js and npm.
- Python 3.13.
- Chromium installed through Playwright for local backend development.
- Windows PowerShell or a compatible shell.

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`. Set `NEXT_PUBLIC_API_BASE_URL` if the backend is
not at `http://localhost:8000`.

Quality and production commands:

```powershell
npm run lint
npm test
npm run build
```

## Backend: local development

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m playwright install chromium
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Playwright installs a managed Chromium build. No WeasyPrint, GTK, or Pango
installation is needed. The API health check is at
`http://127.0.0.1:8000/health`.

Backend checks (from `backend/`):

```powershell
pytest
ruff check .
ruff format --check .
```

## Production backend

Build the supplied image from the repository root:

```powershell
docker build -t invoxa-backend ./backend
docker run --rm -p 8000:8000 invoxa-backend
```

The image installs Playwright Chromium's Linux system dependencies and local
Noto fonts, runs as a non-root user, and uses `/tmp` for expiring session work.
Do not mount persistent invoice storage. Production deployments must terminate
TLS at a trusted proxy, restrict network exposure, and apply appropriate
request rate and body-size limits. Keep one application worker per container
unless session routing and temporary-directory isolation are configured for
multiple workers.

Settings may be supplied as environment variables (see
`backend/.env.example`): upload limit, session TTL, temporary root, PDF page
margin, rendering timeout, and maximum concurrent render jobs.

## Current implementation and limits

The backend recognizes and parses generic UBL, UN/CEFACT CII, FatturaPA v1.2,
and ebInterface 6.1 to the extent listed in
[supported formats](docs/SUPPORTED_FORMATS.md). Profile identifiers can be
recognized without implementing their validation rules. Official
schema/profile validation artifacts are not bundled, and every parsed
document reports `NOT_VALIDATED`. PDF generation renders normalized invoice
data through a controlled Jinja2 template and Playwright's Chromium. It does
not modify the source invoice.

There is no application database, cloud storage, account system, authentication,
or external document-processing API. Processing uses local temporary sessions
which expire and are cleaned up. See the [security requirements](docs/SECURITY_REQUIREMENTS.md)
and [rendering design](docs/PDF_RENDERING.md).

## Data preservation

Source invoice values must remain unchanged. INVOXA must not translate
descriptions or source values, rewrite identifiers, correct source values,
invent missing information, or silently discard unsupported fields. Language
settings affect static PDF presentation labels only.
