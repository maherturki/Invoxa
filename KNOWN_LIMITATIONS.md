# INVOXA Known Limitations

## Profile and validation limitations

- UBL and CII now execute independent line-total and payable-total consistency
  checks; passing these checks is not EN 16931 or national conformance.

- Peppol 3.1.0 validation is unsupported.
- Factur-X/ZUGFeRD profile validation and Factur-X/ZUGFeRD conformance are unsupported.
- Hybrid inspection checks attachment extraction and selected metadata/relationship
  consistency; it does not execute the Factur-X/ZUGFeRD profile XSD or Schematron.
- PDF/A-3 generation adds PDF/A identification, an ICC output intent and embedded
  source XML; independent PDF/A conformance is reported only when VeraPDF is configured.
- Factur-X 1.10/ZUGFeRD 2.6 profile validation is blocked until an independently
  redistribution-cleared official package is established.
- XRechnung CII CreditNote, CVD and unsupported Extension combinations are
  not claimed.
- FatturaPA and ebInterface national XSD/business validation is unsupported.
- CII CreditNote support for XRechnung is not claimed.
- NLCIUS-CII G-account and CII CreditNote combinations are unsupported.
- Dutch G-account support is limited to the official UBL Invoice fixture/profile.
- KSeF FA(3) parsing and XSD validation are implemented only for schema
  `1-0E`; business rules, code lists and KSeF submission/acceptance are unsupported.
- Facturae parsing/PDF rendering is implemented for parser-tested structures;
  identification and normalized parsing are not XSD, business-rule, signature,
  or FACe conformance validation.
- CIUS-PT remains unsupported; no authoritative current artifact package was
  established.
- Denmark OIOUBL 2.1 remains unsupported because the authoritative production
  package could not be reached, pinned or checksum-verified.
- Norway EHF remains documentation-only; no independent EHF validation stage
  was added because it is UBL/Peppol-based and no cleared national artifact was established.
- Finnish Finvoice 3.0 and TEAPPSXML 3.0 remain blocked because exact
  redistributable XSD/fixture/license evidence was not established.
- Sweden uses Peppol BIS as the current applicable implementation; Svefaktura
  1.0 remains legacy/documented only and is not a separate runtime format.
- ISDOC 6.0.2 parsing and verified XSD validation are implemented. The pinned
  Schematron declares `queryBinding="xslt2"` and is not executed by the runtime;
  cryptographic signature verification and ISDOC.PDF extraction are unsupported.
- Slovenia e-SLOG 2.0 parsing, verified invoice XSD, and independent
  business-rule/code-list subsets execute. The official package publishes no
  Schematron; cryptographic signature verification is not implemented.
- Croatia Fiscalization 2.0/eRačun remains blocked because exact 2026
  UBL/CII schemas, validator rules and KPD code-list evidence were not established.
- Peppol 3.1.0 profile rules are blocked until license/redistribution and an
  official artifact package are established.
- Passing implemented stages do not override an unavailable mandatory stage.
  The API reports partial or unsupported validation instead of a fully validated
  result when required checks were not run.

## Operational limitations

- Session storage is process-local.
- Run one application worker per container. Multi-worker deployment is
  unsupported unless external session affinity routes requests to their
  creating process and temporary-directory cleanup is isolated per worker; no
  cross-process session store is implemented.
- CORS origins must be configured for the production frontend/backend hosts.
- The frontend status section is an operational display, not a legal compliance
  verdict.
- API outcomes distinguish `valid`, `valid_with_warnings`,
  `partially_validated`, `validation_unsupported`, `validation_failed`,
  `unsupported_format`, and `parsing_failed`; profile-specific versions and
  individual stage results remain authoritative for determining what ran.

## Source preservation

The normalized model preserves unmapped fields where parser adapters explicitly
capture them. It is not a byte-for-byte XML round-trip model.

## Compliance limitations

A generated PDF is not proof of standards conformance, independent PDF/A-3 conformance,
national acceptance, or legal validity.

## European coverage limitations

- The European country inventory is a research baseline, not a verified
  implementation matrix.
- Many national mandates, versions and machine-readable artifacts remain
  unknown or require authority-confirmed updates.
- Country-specific legal applicability is not implementation approval.

## Artifact governance limitations

- The manifest records exact checksums for current key runtime artifacts.
- License review remains incomplete for OASIS package details and several
  third-party/profile packages.
- Missing or changed artifacts block integrity-aware validation stages.
- No latest-release implicit substitution is implemented.
