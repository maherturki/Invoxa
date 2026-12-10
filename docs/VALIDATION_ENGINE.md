# INVOXA Validation Engine

INVOXA separates parsing, PDF rendering and standards validation. A successful
parse does not imply that the invoice is XSD-, EN 16931- or profile-valid.

## Implemented scope

- XML well-formedness for all detected XML documents.
- UBL 2.1 Invoice and CreditNote XSD validation using the OASIS UBL 2.1
  package.
- Generic EN 16931 Schematron/business-rule validation for UBL 2.1 and CII
  D16B using pinned 1.3.17 precompiled XSLT artifacts.
- CII D16B XSD validation using the coupled package copied from the
  ConnectingEurope `validation-1.3.17` tag.
- Independent `peppol_status` stage. Exact Peppol UBL identifiers are detected,
  but the Peppol stage is currently `UNSUPPORTED` until redistribution terms
  and an official, release-pinned build are verified.
- XRechnung 3.0.2 CIUS validation for UBL Invoice, UBL CreditNote and CII
  D16B Invoice using KoSIT validator configuration `v2026-08-31`, CEN EN 16931
  Schematron 1.3.16 and XRechnung Schematron 2.6.0.
- Factur-X/ZUGFeRD profile identification and hybrid attachment extraction.
  Profile-specific D22B/D25A validation and PDF/A-3 conformance remain
  unsupported because no pinned official package has been licensed and bundled.
- Italian FatturaPA FPA12/FPR12 and Austrian ebInterface 6.1 parsing are
  implemented. National XSD/status validation remains unsupported until exact
  redistributable official artifacts are pinned.
- Separate XRechnung Extension status for UBL Invoice only. CVD is identified
  but remains `UNSUPPORTED`; no CII or CreditNote Extension capability is claimed.
- Code-list bindings packaged inside the official EN 16931 XSLT bundles are
  reported through the official findings; they are not duplicated by a
  handwritten validator.

XRechnung, Factur-X/ZUGFeRD and national-CIUS profile validation are
unsupported. Peppol BIS Billing 3.0 is UBL-only in INVOXA's current profile
implementation; CII is not executed through a Peppol profile path.

## Artifact versions

- OASIS UBL 2.1, dated 2013-11-04.
- EN 16931 UBL validation 1.3.17.
- EN 16931 CII validation 1.3.17.
- CII D16B XSD from CII package commit
  `6e35e0ab8b09eb183f7d84b282e24ef95f9f5715`, tag `validation-1.3.17`,
  licensed under EUPL 1.2.
- Peppol repository tag `3.1.0` commit
  `35f81dfd97a01043af84e4c546686fd6ff824877` was investigated but is not
  bundled or executed. The tag predates the latest published
  3.0.22-hotfix release and no clear machine-readable artifact license was
  established.
- XRechnung 3.0.2 / KoSIT configuration `v2026-08-31`, full commit
  `b436fc4bf05ad501ab5cbb4a53fdffee3d4e18be`, release archive SHA-256
  `2530cd107c414511c5d0462ec10f886910395abfca820db82e83d70bf01221a8`.
  CEN rules 1.3.16 and XRechnung rules 2.6.0 are bundled as precompiled XSLT.
- Artifacts are licensed and sourced as recorded in
  `PHASE8_VALIDATION_ARTIFACT_PLAN.md`.

## Execution stages

Each stage returns `NOT_RUN`, `PASSED`, `FAILED`, `NOT_APPLICABLE`,
`UNSUPPORTED`, or `EXECUTION_ERROR`.

The result includes:

- Overall status.
- Syntax, XSD, EN 16931, Peppol, XRechnung CIUS, XRechnung Extension,
  XRechnung CVD, code-list and profile stages.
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
XSD resolution is limited to locally bundled UBL and CII packages. EN 16931
rules execute offline with SaxonCHE against pinned EUPL-licensed XSLT
artifacts. Peppol rules are not executed until a verified, redistributable
package is available. Invoice XML cannot select arbitrary schemas or resources.

## Limitations

- CII D16B XSD validation is implemented for the D16B package.
- Generic EN 16931 validation is not national-profile validation.
- CII CreditNote XRechnung CIUS is not claimed: no authoritative positive
  fixture or conformance test established support in this release.
- Profile-specific Peppol, Factur-X/ZUGFeRD and most national CIUS packages
  are not bundled or claimed. XRechnung CVD is identified but unsupported.
