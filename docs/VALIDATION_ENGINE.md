# INVOXA Validation Engine

INVOXA separates parsing, PDF rendering and standards validation. A successful
parse does not imply that the invoice is XSD-, EN 16931- or profile-valid.

## Implemented scope

- XML well-formedness for all detected XML documents.
- UBL 2.1 Invoice and CreditNote XSD validation using the OASIS UBL 2.1
  package.
- Generic EN 16931 Schematron/business-rule validation for UBL 2.1 and CII
  D16B using pinned 1.3.17 precompiled XSLT artifacts.
- Code-list bindings packaged inside the official EN 16931 XSLT bundles are
  reported through the official findings; they are not duplicated by a
  handwritten validator.

The CII D16B XSD stage is explicitly `UNSUPPORTED` until an exact official
matching XSD package is pinned and verified. Peppol BIS, XRechnung,
Factur-X/ZUGFeRD and national-CIUS profile validation are unsupported.

## Artifact versions

- OASIS UBL 2.1, dated 2013-11-04.
- EN 16931 UBL validation 1.3.17.
- EN 16931 CII validation 1.3.17.
- Artifacts are licensed and sourced as recorded in
  `PHASE8_VALIDATION_ARTIFACT_PLAN.md`.

## Execution stages

Each stage returns `NOT_RUN`, `PASSED`, `FAILED`, `NOT_APPLICABLE`,
`UNSUPPORTED`, or `EXECUTION_ERROR`.

The result includes:

- Overall status.
- Syntax, XSD, EN 16931, code-list and profile stages.
- Detected syntax and profile.
- Exact artifact versions.
- Validation timestamp.
- Structured error, warning and informational findings.

Each finding preserves a rule identifier when supplied by SVRL, severity,
message, location, source artifact and artifact version.

## API

Validation runs automatically after successful parsing.

- `POST /api/conversions` includes a `validation` result.
- `GET /api/conversions/{session_id}` includes the same session result.
- `GET /api/conversions/{session_id}/validation` returns the isolated
  session validation result.

Validation failures do not corrupt the parsed invoice or prevent PDF
generation.

## Security

The XML parser disables entities, DTD loading and network resolution.
XSD resolution is limited to locally bundled UBL files. EN 16931 rules execute
offline with SaxonCHE against pinned EUPL-licensed XSLT artifacts. Invoice XML
cannot select arbitrary schemas or resources.

## Limitations

- CII D16B XSD validation is unsupported in this release.
- Generic EN 16931 validation is not national-profile validation.
- Profile-specific Peppol, XRechnung, Factur-X/ZUGFeRD and CIUS packages are
  not bundled or claimed.
