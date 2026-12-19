# INVOXA — Consolidated Release Closure Report

**Report date:** 2026-12-12  
**Repository:** maherturki/Invoxa  
**Branch:** main

## 1. Executive verdict

The stabilization work is substantially release-ready for ordinary invoice parsing,
normalized rendering, explicit validation-status reporting, temporary sessions,
and PDF preview/download. The repository should not be described as complete
European e-invoicing validation or as generating PDF/A-3.

The closure pass resolved the two reported Ruff import-order findings, removed
the Vitest/Vite config-loader warning, added a representative cross-format PDF
rendering matrix, and made the one-worker Docker/startup configuration explicit.
National and profile conformance gaps remain where official redistributable
artifacts or authoritative rule sets are unavailable.

**Recommended final release decision:** conditional release for the documented
parsing/PDF workflow, with validation limitations and PDF/A-3 absence displayed.
Do not approve compliance, certification, or national acceptance claims.

## 2. Initial findings and report/code discrepancies

Phase 46 and Phase 47 accurately identified the dominant limitations: original
upload retention was removed in the implementation, unsupported validation stages
were made explicit, PDF/A-3 generation remains absent, and one-worker deployment
is retained. The implementation and reports reconcile on those points.

One documentation discrepancy remained: the Facturae row in `KNOWN_LIMITATIONS.md`
described it as identification-only even though the repository contains a parser
and PDF parser test. It is now documented as parser-tested while validation,
XSD, signatures, and FACe submission remain unsupported.

## 3. Issues identified

1. Ruff import-order findings in `backend/app/formats/facturae.py` and
   `backend/app/formats/ksef.py`.
2. Vitest/Vite native config-loader warning.
3. PDF matrix was not representative enough across KSeF, e-SLOG, ISDOC,
   Facturae, FatturaPA, credit notes, and multi-page rendering.
4. Docker and Windows startup examples did not state worker count explicitly.
5. Public documentation needed stronger ordinary-PDF versus PDF/A-3 wording.
6. Existing capability docs contained stale duplicate KSeF/Facturae classifications.

## 4. Issues fixed

- Reordered imports in the two adapter modules and ran Ruff autofix where needed.
- Renamed `frontend/vitest.config.ts` to `frontend/vitest.config.mts` and changed
  alias resolution to `import.meta.dirname`.
- Added 5 cross-format PDF rendering cases to
  `backend/tests/unit/test_pdf_rendering.py`, plus existing credit-note and
  multi-page coverage remains present.
- Added `--workers 1` to the Docker command and `workers=1` to the Windows
  development launcher.
- Updated [README.md](../../../README.md),
  [VALIDATION_LIMITATIONS.md](../../validation/VALIDATION_LIMITATIONS.md), and
  [EUROPEAN_FORMAT_PROFILE_CATALOG.md](EUROPEAN_FORMAT_PROFILE_CATALOG.md)
  to distinguish ordinary PDF, parsing, validation, and unsupported stages.

## 5. Validation capability matrix

| Profile or syntax | Detection | Parsing | XSD/Rules | Signature | Status |
|---|---|---|---|---|---|
| Generic UBL 2.1 | Implemented | Implemented | Selected generic XSD | Not full | Partially supported |
| UN/CEFACT CII D16B | Implemented | Implemented | Selected D16B/EN stages | Not full | Partially supported |
| EN 16931 UBL/CII | Implemented | Implemented | Selected Schematron/XSD | Not full | Partially supported |
| Peppol BIS 3.x | Implemented | Implemented | Profile rules blocked | Not full | Partially supported / validation unsupported |
| XRechnung UBL/CII | Implemented | Implemented | Partial/block-gated KOSIT/CIUS stages | Not full | Partially supported |
| Factur-X/ZUGFeRD CII | Implemented | Implemented | Profile-specific validation unsupported | Not full | Partially supported |
| FatturaPA 1.2 | Implemented | Implemented | XSD/SdI rules unsupported | Not full | Partially supported |
| ebInterface 6.1 | Implemented | Implemented | National XSD/rules unsupported | Not full | Partially supported |
| e-SLOG 2.0 | Implemented | Implemented | XSD/business subset; signature blocked | Not full | Partially supported |
| ISDOC 6.0.2 | Implemented | Implemented | XSD; Schematron/signature limited | Not implemented | Partially supported |
| Facturae 3.2.2 | Implemented | Parser/PDF tested | XSD/rules/signatures unsupported | Not implemented | Partially supported |
| KSeF FA(3) 1-0E | Implemented | Implemented | Official XSD; code-list availability-gated | Not full | Partially supported |
| NLCIUS/SI-UBL | Implemented | Implemented | Selected official Schematron; license-gated | Not full | Partially supported |
| RO_CIUS 1.0.1 | Implemented | Implemented | National package incomplete | Not full | Partially supported/detection |
| Croatia HR CIUS/eRačun | No | No | No | No | Unsupported |
| Denmark OIOUBL | No | No | No | No | Unsupported |
| Norway EHF | Documentation only | No | No | No | Unsupported |
| Finland Finvoice/TEAPPSXML | No | No | No | No | Unsupported |
| Sweden Svefaktura | Legacy/documented only | No | No | No | Unsupported |
| Portugal CIUS-PT | No | No | No | No | Unsupported |
| Croatia, Estonia, Lithuania, Cyprus, Hungary, Malta, Serbia and Turkey | Registry/documentation only where listed | No separate adapter unless identified elsewhere | No cleared runtime rules | Not full | Unsupported/detection-only |

## 6. Official artifacts and licensing

The repository manifest and existing artifact-governance tests remain the source
of truth for pinned artifacts, checksums, availability, and license gates.
Official sources referenced by the implementation include UBL 2.1, UN/CEFACT
CII D16B, European Commission EN 16931 supporting artifacts, Peppol BIS Billing,
XRechnung/KOSIT releases, FatturaPA documentation, Polish KSeF releases, Dutch
NLCIUS/SI-UBL releases, e-SLOG, ISDOC, and Facturae sources.

No restricted Peppol, XRechnung, FatturaPA, KSeF, NLCIUS, or national package
was represented as approved redistribution. Blocked artifacts remain
`UNSUPPORTED` or availability-gated rather than passing.

## 7. Blocked issues

- Complete FatturaPA runtime XSD and deterministic SdI business-rule coverage:
  blocked by incomplete verified official runtime package/rule redistribution.
- Peppol BIS runtime validation: profile/XSD/Schematron package and redistribution
  clearance are incomplete.
- XRechnung CII CreditNote/CVD and unsupported extension combinations:
  blocked or unsupported combinations remain explicitly gated.
- Factur-X/ZUGFeRD profile validation and PDF/A-3: official profile packages,
  PDF conformance, and redistribution evidence remain incomplete.
- PDF/A-3 generation: deliberately out of scope and still unsupported.
- Several national profiles: no exact pinned artifact, positive/negative fixture,
  or redistribution-clearance evidence was established.

## 8. PDF rendering matrix and results

Automated representative coverage is in
`backend/tests/unit/test_pdf_rendering.py` and includes:

- UBL and CII official examples.
- FatturaPA official invoice examples.
- KSeF official 1-0E positive fixture.
- e-SLOG official and synthetic invoices.
- ISDOC 6.0.2 synthetic credit note.
- Facturae parser/PDF test.
- Credit-note title/reference behavior.
- Five localized PDF label sets.
- Multiple pages and repeated table headers.
- 80-line overflow fixture.
- Unicode text and decimal formatting.
- Payment, withholding, unmapped-field, and external-request isolation tests.

Targeted final matrix result: **10 PDF matrix/pagination tests passed**.
Full PDF tests remain included in the 263-test backend result.

No PDF/A-3 generation is advertised or implemented. Chromium-generated output
is explicitly ordinary PDF output.

## 9. Security and privacy test results

Existing automated tests cover secure XML parsing, malformed XML, oversized
uploads, session isolation, expiry/orphan cleanup, external-request blocking,
HTML escaping, and original-byte cleanup. Full backend pytest passed:

- **263 passed**
- 1 FastAPI/Starlette deprecation warning from test infrastructure

No invoice content was deliberately logged or returned as application logs.
Original invoice bytes are not retained after parsing. Session cleanup remains
process-local and is not represented as multi-worker-safe.

## 10. Frontend and browser E2E results

- Vitest: **4 files, 22 tests passed**
- ESLint: **passed**
- Production build: **passed**
- Playwright Chromium: **1 E2E test passed**
- Vite config-loader warning: **resolved** with `vitest.config.mts` and
  `import.meta.dirname`

The Chromium workflow covered upload, parsing/validation separation, PDF
generation, preview/download controls, and reset behavior. Unsupported formats,
malformed invoices, API failures, and locale matrices remain covered where the
existing unit/component and E2E suites implement them.

## 11. Full regression commands

Backend:

- `python -m pytest` — 263 passed
- `python -m ruff check app tests` — passed
- Targeted PDF matrix command — 10 passed

Frontend:

- `npm.cmd test -- --run` — 22 passed
- `npm.cmd run lint` — passed
- `npm.cmd run build` — passed
- `npm.cmd run test:e2e` — 1 passed

## 12. Git closure

Final closure commits created locally:

1. `99fdc40` — `fix(tooling): resolve lint and Vitest config findings`
2. `a6f9b09` — `test(pdf): add cross-format rendering matrix coverage`
3. `ac751e1` — `docs(release): document closure status and one-worker deployment`

All closure commits use author and committer **Maher Turki
<maherturki25@gmail.com>** and contain no Copilot co-author trailer.

## 13. Remaining release risks

- National validation coverage remains partial or unsupported for many formats.
- PDF/A-3 generation is absent.
- Artifact governance is incomplete for several restricted or unavailable
  official packages.
- One-worker deployment is required; the session store is process-local.
- HTTPS termination and production network controls remain deployment duties.
- A browser/manual visual review is not a substitute for independent standards
  certification.

## 14. Final recommendation

Release as a truthful ordinary-PDF invoice parsing and rendering product only
if the UI and documentation preserve the explicit unsupported/partial stages.
Do not release with compliance, certification, or complete European validation
language unless independently verified evidence is added.
