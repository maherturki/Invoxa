# Phase 30 — Slovenia: e-SLOG 2.0

## Executive decision

**IMPLEMENTED WITH LIMITATIONS**

e-SLOG 2.0 root/namespace detection and dedicated parsing are implemented. Official invoice and envelope XSD validation are blocked until redistribution/licensing evidence is established.

## Official research

- UJP/GOV.SI lists e-SLOG 2.0 as an electronic invoice/document structure.
- EPOS lists e-SLOG 2.0 invoice documentation with the August 2020 package.
- Namespace: `urn:eslog:2.00`.
- Root: `<Invoice>`.
- The format is a distinct EDIFACT-like XML structure, not UBL or Peppol syntax.

## Implemented

- Exact e-SLOG 2.0 detection.
- Dedicated parser for invoice number, dates, parties, lines, VAT, currency and totals.
- Independent e-SLOG status and blocked XSD status.
- Frontend/API fields.
- Synthetic invoice fixture.

## Unsupported

- Official XSD validation.
- Envelope XSD validation.
- EN 16931 profile validation.
- National business-rule/Schematron validation.
- Digital-signature cryptographic verification.
- FURS acceptance or transmission.

## Artifact status

Official invoice/envelope packages were identified, but no clear redistribution license or fixture license was established. They are therefore not bundled or registered for runtime XSD use.

## Official artifact hashes

- Invoice XSD: `CC6CD50A390E0F5DB72F42A532E2FC6947D7346C52F71C54BE86DB0C0F9C9FCE`
- Official sample: `CD909162E84FDD584E4A9BEB6ED83BF3FB64C864944D77D3E51D2D1EDECD6EE0`
- Envelope XSD: `784E4B5BB9322BFBCFF3D2019EC938E88C49ECC9770BBEFC4465928A6F50D4E`
- Synthetic fixture: `15934A6372901BEADDAB58BC06E254E985A09EAD968E865C217725DBBE9722A7`

## Test and smoke results

- Full backend pytest suite: 106 tests passed.
- Ruff: passed.
- `pip check`: passed.
- Frontend ESLint: passed.
- Frontend Vitest: 18 tests passed.
- Frontend production build: passed.
- Live API: synthetic e-SLOG invoice parsed successfully; XSD remained explicitly unsupported.
- Real PDF: 50,988 bytes generated for the e-SLOG session.
