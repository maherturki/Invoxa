# INVOXA Pre-Production Release Audit

**Audit date:** 2026-12-13
**Repository:** maherturki/Invoxa
**Branch:** main
**Baseline:** latest committed implementation and `INVOXA_COMPLETE_EUROPEAN_COVERAGE_AND_RELEASE_REPORT.md`

## 1. Definitive release decision

**CONDITIONAL GO — LIMITED PRODUCTION RELEASE**

INVOXA passed the core implementation, PDF, security-session, and browser-workflow
checks. The launch scope must remain ordinary PDF conversion. National authority
acceptance and complete national-profile compliance are not claimed.

## 2. Format/profile capability matrix

| Profile family | Detection | Parser/PDF evidence | Validation status |
|---|---|---|---|
| Generic UBL 2.x and EN 16931 UBL | Exact and generic detection | Production UBL parser and ordinary PDF | Syntax and selected EN 16931 stages; official XSD availability-gated |
| UN/CEFACT CII / EN 16931 CII | Exact syntax/profile detection | Production CII parser and ordinary PDF | Selected EN 16931 stages; not national conformance |
| Peppol BIS Billing 3.x | Exact/ambiguity-aware | UBL/CII parsers and PDF pipeline | Official profile package blocked; stages not passed |
| XRechnung UBL/CII | Exact CII/UBL detection | Production parsers and PDF | KOSIT stages availability-gated |
| Factur-X/ZUGFeRD CII | CII and hybrid PDF attachment detection | Generic CII parser; ordinary and PDF/A-3 PDF pipeline | Generic PDF/A-3 supported; profile conformance unsupported |
| FatturaPA | Exact namespace/profile detection | Dedicated parser and production PDF | Opt-in official XSD plus code/business subset |
| ebInterface 6.1 | Exact namespace/profile detection | Dedicated parser and production PDF | Official national stages unsupported |
| e-SLOG 2.0 | Exact namespace/profile detection | Dedicated parser and production PDF | Official XSD/business/code subset only |
| ISDOC 6.0.2 | Exact namespace/profile detection | Dedicated parser and production PDF | XSD and selected Schematron; signatures unsupported |
| Facturae 3.2.2 | Exact namespace/profile detection | Dedicated parser and production PDF | XSD/business/signatures unsupported |
| KSeF FA(3) 1-0E | Exact namespace/profile detection | Dedicated parser and production PDF | Pinned XSD/code subset; submission/acceptance unsupported |
| NLCIUS/SI-UBL | Exact IDs and NLCIUS-CII detection | UBL/CII parsers and PDF pipeline | License-gated official selected rules |
| RO_CIUS | Exact and prefix variants | Generic UBL parser and PDF pipeline | National package unsupported |
| OIOUBL | Exact profile identifier | Shared production UBL parser and PDF pipeline | National rules unsupported; partial support only |
| EHF | Exact DIFI/EHF identifier | Shared production UBL parser and PDF pipeline | National rules unsupported; partial support only |
| HR-CIUS/eRačun | Exact Croatian CIUS identifier | Shared production UBL parser and PDF pipeline | KPD/rules/Fiscalization not claimed |
| CIUS-PT | Exact CIUS-PT identifier | Shared production UBL parser and PDF pipeline | National package unsupported; partial support only |
| Svefaktura/SFTI | Exact namespace/profile/identifier evidence | Shared production UBL parser and PDF pipeline | National rules unsupported; partial support only |
| Finvoice | Exact root/profile evidence | Dedicated Finvoice/TEAPPSXML parser and PDF pipeline | National package unsupported; partial support only |
| TEAPPSXML | Exact root/profile evidence | Dedicated Finvoice/TEAPPSXML parser and PDF pipeline | National package unsupported; partial support only |

The shared UBL parser is acceptable for OIOUBL, EHF, HR-CIUS, CIUS-PT and
Svefaktura because each is identified separately and uses UBL semantic mappings;
this does not imply national CIUS or authority conformance.

## 3. Parser and PDF evidence

- Full backend: 310 passed.
- Targeted parser suite: 7 tests passed for exact UBL national profiles and
  Finvoice/TEAPPSXML coverage.
- PDF, PDF/A-3 and validation suites: 108 tests passed.
- Real ordinary PDF API probe: official EN 16931 UBL fixture produced
  `application/pdf` through the production Playwright/Chromium pipeline.
- PDF matrix verified UBL, CII, FatturaPA, KSeF, ISDOC, e-SLOG, Facturae,
  credit notes, 45/80-line multipage invoices and Unicode/multilingual content.
- The veraPDF matrix recorded 11 PDF/A-3B cases: all compliant, all page
  requirements met, all text checks met, and all embedded XML hashes matched
  source XML hashes.

## 4. Validation capability

- Detection and parsing do not set successful national validation.
- Validation stages are independent: syntax, XSD, EN 16931/Schematron,
  country/profile, code-list, consistency and signature stages retain separate
  statuses.
- Missing artifacts are blocked or unsupported, never passed.
- Peppol, Factur-X/ZUGFeRD, Facturae, ebInterface, FatturaPA national profile
  packaging and required signatures retain explicit unsupported/blocked limits.
- KSeF, NLCIUS/SI-UBL, XRechnung, FatturaPA, ISDOC and e-SLOG report only their
  implemented and pinned stages.

## 5. Frontend/API workflow

- Vitest: 24 tests passed.
- ESLint: passed.
- TypeScript: passed.
- Production build: passed.
- Playwright: valid invoice preview/download, malformed XML, and unsupported
  syntax workflows passed in the final run.
- Frontend states distinguish successfully parsed results from validation
  unsupported/partial/failed outcomes and do not render unsupported documents
  as successful invoices.

## 6. PDF/A-3 and hybrid documents

- Ordinary PDF generation is separate from PDF/A-3.
- PDF/A-3B output embeds the original XML, preserves original bytes, and reports
  attachment relationship/MIME metadata.
- veraPDF evidence exists for 11 matrix cases.
- PDF/A-3B conformance is not presented as Factur-X/ZUGFeRD profile conformance.
- Hybrid PDF attachment extraction retains attachment metadata and source checksum.

## 7. Security and privacy

- XML parsing uses `resolve_entities=False`, `no_network=True`, `load_dtd=False`,
  `recover=False`, and `huge_tree=False`.
- Uploads are limited to XML/PDF, checked for file signature/content mismatch,
  and capped at 25 MB.
- Sessions are UUID-isolated temporary directories with TTL cleanup and orphan
  cleanup; success and error paths return no invoice history.
- Cleanup logs class names and never invoice content.
- CORS is explicit and production mode rejects wildcard/localhost origins.
- PDF rendering uses local Jinja2 templates and Playwright Chromium; no external
  document-processing or AI API is used.
- No permanent invoice database or invoice telemetry path is implemented.
- This audit does not claim independent GDPR certification.

## 8. Production configuration

Required environment variables and settings:

- `ENVIRONMENT=production`
- `CORS_ORIGINS=https://<exact-frontend-origin>`
- `MAX_UPLOAD_BYTES` (default 26214400)
- `SESSION_TTL_SECONDS` (default 1800)
- `TEMP_ROOT` to an application-writable ephemeral directory
- `PDF_PAGE_MARGIN_MM` (default 18)
- `PDF_RENDER_TIMEOUT_SECONDS` (default 30)
- `PDF_MAX_CONCURRENT_JOBS` (default 2)
- `VERAPDF_EXECUTABLE` and `PDF_VERIFICATION_TIMEOUT_SECONDS` where independent
  PDF/A verification is required

Runtime prerequisites:

- Python 3.13
- Node.js/npm for the Next.js frontend
- Playwright Chromium installed for backend rendering
- Local fonts/static assets; no additional Docker requirement
- TLS terminated by a trusted HTTPS proxy
- One application worker per process because sessions are process-local
- Body-size limits and request/worker concurrency controls at the proxy/server

## 9. Exact deployment instructions

Backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m playwright install chromium
Copy-Item .env.production.example .env
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Set `NEXT_PUBLIC_API_BASE_URL` to the public HTTPS backend origin.

Frontend:

```powershell
cd frontend
npm install
npm run build
npm run start
```

Deploy behind HTTPS, restrict CORS to exact frontend origins, restrict request
body size to 25 MB or less, and set upload/session/proxy timeouts. Do not expose
`/tmp/invoxa` persistently or mount it across application workers.

## 10. Test and verification results

| Check | Result |
|---|---|
| Backend pytest | 310 passed |
| Backend Ruff | passed |
| Frontend Vitest | 24 passed |
| Frontend ESLint | passed |
| Frontend TypeScript | passed |
| Frontend production build | passed |
| Playwright | 3 passed: valid, malformed, unsupported |
| PDF/PDF-A3/validation targeted suite | 108 passed |
| National/Finvoice parser targeted suite | 7 passed |
| veraPDF PDF/A-3 matrix | 11 cases compliant |

## 11. Fixes and commits

- `c5991f4` — fixed exact Croatian HR-CIUS/eRačun detection for
  `urn:cen.eu:en16931:2017#compliant#urn:hr:cius`.
- `eea856c` — expanded Playwright coverage to include valid PDF preview/download,
  malformed XML, and unsupported XML workflows.
- `0eae628` — published the final pre-production release audit and updated the
  complete European coverage report.

## 12. Remaining limitations and operational restrictions

- National authority acceptance is not established.
- Many official schemas, Schematron bundles, code lists and signature packages
  remain unavailable or not redistributable.
- Peppol, Factur-X/ZUGFeRD profile validation and ebInterface/Facturae national
  stages remain unsupported or partial.
- Sessions are process-local; multiple workers require affinity or shared session
  routing and isolated cleanup.
- Independent veraPDF verification is only available when configured.
- Browser PDF output must be verified against the production Chromium build;
  PDF/A-3 profile evidence is separate from invoice-profile conformance.

## 13. Final Git status

Final audit commits remain on `main`. Do not push or deploy until explicit
authorization.
