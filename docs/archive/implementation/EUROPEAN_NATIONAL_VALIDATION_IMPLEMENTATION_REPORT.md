# European National Validation Implementation and Release Report

**Evidence date:** 2026-12-13

## Release status

INVOXA exposes parser, syntax, XSD, EN 16931, profile/national, code-list,
cross-field, monetary, hybrid, signature, and PDF/A-3 validation stages
separately. API and frontend outcomes distinguish `valid`,
`valid_with_warnings`, `partially_validated`, `validation_unsupported`, and
`validation_failed`, `unsupported_format`, and `parsing_failed`. A profile is
not reported as fully validated when a mandatory check is unavailable or was
not executed.

No European national profile in the current inventory is claimed as completely
implemented and conformant. Executable validation is partial and scoped to the
exact versions and stages listed in
[EUROPEAN_VALIDATION_IMPLEMENTATION_MATRIX.md](./EUROPEAN_VALIDATION_IMPLEMENTATION_MATRIX.md).

## Implemented and verified components

- Supported UBL 2.1 and CII D16B document combinations parse and run EN 16931
  rules version 1.3.17, independent cross-field and monetary reconciliation,
  and applicable profile stages.
  CII D16B XSD validation is available. UBL XSD execution is license-gated, so
  affected UBL outcomes remain partial.
- Cross-field and monetary checks report `INVOXA-MON-001` for line-total
  mismatch and `INVOXA-MON-002` for payable-total reconciliation mismatch.
  Incomplete inputs remain `NOT_RUN`; these checks do not replace EN 16931 or
  national rules.
- Factur-X/ZUGFeRD hybrid handling extracts and identifies embedded XML, checks
  attachment relationships/MIME and source-byte consistency, and exposes a
  separate hybrid consistency stage. Official profile XSD/Schematron validation
  remains blocked.
- e-SLOG 2.0, ISDOC 6.0.2, and KSeF FA(3) 1-0E execute the documented parser,
  schema, code-list, and rule subsets. Their aggregate results remain partial
  because complete mandatory national validation is not implemented.
- PDF/A-3B generation is independently checked by veraPDF when configured. It
  is distinct from Factur-X/ZUGFeRD conformance and invoice-profile validation.

## Release test evidence

- Backend `python -m pytest`: **271 passed**, with one non-failing
  Starlette/httpx deprecation warning.
- Backend Ruff: **passed**.
- Frontend Vitest: **24 passed**; ESLint and TypeScript checks: **passed**.
- Frontend production build: **passed**.
- Playwright: **1 passed**, exercising upload, parsing, validation display, PDF
  generation, and download.
- Independent PDF/A-3B matrix: **11/11 passed** with veraPDF 1.30.4 and the
  `PDF/A-3b validation profile`. Cases cover UBL, CII, FatturaPA, KSeF, ISDOC,
  e-SLOG, Facturae, credit note, multi-page, multilingual, and large invoices.
  Each case verified page/text expectations and exact source/extracted XML
  SHA-256 equality. See
  [the PDF/A-3B report](./PDF_A3B_CONFORMANCE_COMPLETION_REPORT.md) and
  `backend/tests/artifacts/verapdf/`.
- The full backend suite includes official-fixture governance, positive and
  negative national/profile cases, XML external-entity protections, session
  cleanup privacy checks, and rendering isolation regressions.

## Profile support classification

- **Fully implemented and independently verified:** generic PDF/A-3B generation
  and container conformance for the 11 tested cases only. This is not a claim
  that any national invoice profile is fully supported.
- **Partially implemented:** UBL/CII EN 16931 stages, XRechnung, Factur-X/
  ZUGFeRD hybrid inspection, FatturaPA, ebInterface, Facturae, NLCIUS/SI-UBL,
  KSeF FA(3), e-SLOG, and ISDOC, within their documented versions and stage
  boundaries.
- **Blocked by official artifacts or licensing:** UBL XSD clearance, Peppol
  rules/code lists, Factur-X/ZUGFeRD profile rules, complete XRechnung
  combinations, and multiple national schema/rule packages.
- **Not implemented:** country/profile runtime validators listed as
  `NOT_IMPLEMENTED` in the matrix, including Croatia HR CIUS/eRačun and
  unverified Iceland/Liechtenstein national scopes.
- **Not independently tested:** no authority-operated national acceptance or
  production transport/submission was tested. Factur-X/ZUGFeRD profile-specific
  XSD/Schematron conformance is blocked, and generic PDF/A evidence does not
  test it.

## Artifact provenance and blockers

The runtime manifest records exact checksums and licensing state; the
[artifact catalog](../historical-audits/EUROPEAN_VALIDATION_ARTIFACT_CATALOG.md) identifies source,
version, and clearance for pinned packages. EN 16931 rules are pinned to 1.3.17;
CII D16B, KSeF FA(3) 1-0E, selected NLCIUS/SI-UBL, ISDOC, and e-SLOG artifacts
have executable stages as described in the matrix.

UBL schema redistribution/use clearance remains incomplete. Peppol BIS Billing
3.0's 3.1.0 rules and code lists, Factur-X 1.10/ZUGFeRD 2.6 profile rules,
complete XRechnung combinations, official FatturaPA validation, current
Facturae validation, complete KSeF rules/code lists, and several national
schemas remain blocked by artifact provenance, licensing, or implementation
gaps. No substitute or fabricated official rules are used.

## Remaining unsupported or partial coverage

- Italy FatturaPA 1.2.3 now supports an opt-in locally acquired official XSD,
  checksum-pinned to `152944F6EEF9F5D69EF6E955EE173B32142B00A8C1C5222FC97DFAB5910E8A8C`.
  The XSD is deliberately not bundled while redistribution terms remain
  unclear; complete SdI business-rule/Schematron validation remains unsupported.
- Czechia ISDOC 6.0.2 now executes the pinned official XSD and a direct
  runtime implementation of selected rules from the official 6.0.2 Schematron
  source. Positive invoice/credit-note fixtures and negative original-reference
  and exchange-rate fixtures pass or fail as asserted. The remaining source
  Schematron rules are not compiled end-to-end, signatures are not
  cryptographically verified, and the profile remains partial.
- Peppol BIS Billing 3.0 is identified, but its official profile validation is
  not executed.
- XRechnung, Factur-X/ZUGFeRD, FatturaPA, ebInterface, Facturae, NLCIUS/SI-UBL,
  KSeF, e-SLOG, and ISDOC are partial within documented profile/version bounds.
- Croatia, Denmark, Finland, Norway, Portugal, and other listed countries remain
  blocked, detection-only, or unsupported as detailed in the matrix and
  `KNOWN_LIMITATIONS.md`.
- The PDF/A matrix proves generic PDF/A-3B container conformance only; it does
  not prove national invoice acceptance, signature validity, or hybrid profile
  conformance.

## Privacy and operations

Invoice sessions and source bytes remain temporary and process-local; the
supported deployment is one application worker per container unless requests
are externally routed to the creating worker. XML parsing disables external
entity resolution, renderer network requests are blocked, and cleanup tests
confirm invoice content is not logged. No invoice database, AI processing, or
external invoice-processing API was introduced.
