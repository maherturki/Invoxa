# INVOXA Validation Engine

INVOXA separates parsing, PDF rendering and standards validation. A successful
parse does not imply that the invoice is XSD-, EN 16931- or profile-valid.

## Implemented scope

- XML well-formedness for all detected XML documents.
- UBL 2.1 Invoice and CreditNote XSD artifacts are present but their validation
  stage returns `UNSUPPORTED` until OASIS package redistribution and commercial
  use are cleared.
- Generic EN 16931 Schematron/business-rule validation for UBL 2.1 and CII
  D16B using pinned 1.3.17 precompiled XSLT artifacts.
- CII D16B XSD validation using the coupled package copied from the
  ConnectingEurope `validation-1.3.17` tag.
- Independent `peppol_status` stage. Exact Peppol UBL identifiers are detected,
  but the Peppol stage is currently `UNSUPPORTED` until redistribution terms
  and an official, release-pinned build are verified.
- XRechnung 3.0.2 identifies UBL and CII D16B Invoice and CreditNote documents.
  The KoSIT rulesets include CIUS, Extension and CVD checks, but those stages
  and XRechnung XSDs return `UNSUPPORTED` while commercial-use/redistribution
  clearance remains unresolved. The licensed CEN EN 16931 1.3.16 check runs as
  a separate stage and is reported independently.
- Factur-X/ZUGFeRD profile identification and generic CII parsing. The current
  official Factur-X 1.10 / ZUGFeRD 2.6 release uses CII D25A-1; the guideline
  identifier alone does not determine the document release. Profile-specific
  validation remains blocked because package redistribution clearance has not
  been established. PDF/A-3 conformance is not checked.
- Italian FatturaPA FPA12/FPR12 and Austrian ebInterface 6.1 parsing are
  implemented. National XSD/status validation remains unsupported until exact
  redistributable official artifacts are pinned.
- Separate XRechnung XSD, CEN EN 16931, CIUS, Extension and CVD stage results.
  `xrechnung_status` remains the aggregate CIUS result for compatibility.
- Code-list bindings packaged inside the official EN 16931 XSLT bundles are
  reported through the official findings; they are not duplicated by a
  handwritten validator.

XRechnung, Factur-X/ZUGFeRD and national-CIUS profile validation are
unsupported. Peppol BIS Billing 3.0 is UBL-only in INVOXA's current profile
implementation; CII is not executed through a Peppol profile path.

### XRechnung 3.0.2 combinations

The KoSIT `v2026-08-31` bundle's UBL/CII rules cover Invoice and CreditNote
documents and contain CIUS, Extension and CVD checks. INVOXA therefore accepts
both `Invoice`/TypeCode `380` and `CreditNote`/TypeCode `381` for generic
parsing and explicit profile identification. This describes source artifact
coverage, not runtime profile-validation support:

| Syntax | Profile variant | Document types in the bundle | Runtime outcome |
|---|---|---|---|
| UBL 2.1 | CIUS | Invoice, CreditNote | CEN EN 16931 1.3.16 runs separately; KoSIT XSD and CIUS stages are blocked |
| CII D16B | CIUS | Invoice, CreditNote | CEN EN 16931 1.3.16 runs separately; KoSIT XSD and CIUS stages are blocked |
| UBL 2.1 | Extension | Invoice, CreditNote | CEN stage is separate; KoSIT XSD and Extension stages are blocked |
| CII D16B | Extension | Invoice, CreditNote | CEN stage is separate; KoSIT XSD and Extension stages are blocked |
| UBL 2.1 | CVD | Invoice, CreditNote | CEN stage is separate; KoSIT XSD and CVD stages are blocked |
| CII D16B | CVD | Invoice, CreditNote | CEN stage is separate; KoSIT XSD and CVD stages are blocked |

Separate result fields are `xrechnung_xsd_status`,
`xrechnung_en16931_status`, `xrechnung_cius_status`,
`xrechnung_extension_status` and `xrechnung_cvd_status`. The legacy
`xrechnung_status` remains the aggregate CIUS outcome. The KoSIT block reason
and artifact-level evidence are returned with the validation result.

## Artifact versions

- OASIS UBL 2.1, dated 2013-11-04.
- EN 16931 UBL validation 1.3.17.
- EN 16931 CII validation 1.3.17.
- CII D16B XSD from CII package commit
  `6e35e0ab8b09eb183f7d84b282e24ef95f9f5715`, tag `validation-1.3.17`,
  licensed under EUPL 1.2.
- Peppol tag `3.0.22` (selected through 2027-02-21) and future mandatory tag
  `3.1.0` (from 2027-02-22; commit
  `35f81dfd97a01043af84e4c546686fd6ff824877`) are tracked in the artifact
  manifest. Neither Peppol rules nor Peppol code lists are bundled or
  executed because redistribution clearance was not established.
- XRechnung 3.0.2 / KoSIT configuration `v2026-08-31`, full commit
  `b436fc4bf05ad501ab5cbb4a53fdffee3d4e18be`, release archive SHA-256
  `2530cd107c414511c5d0462ec10f886910395abfca820db82e83d70bf01221a8`.
  CEN rules 1.3.16 and XRechnung rules 2.6.0 are bundled as precompiled XSLT.
- Artifacts are licensed and sourced as recorded in
  `PHASE8_VALIDATION_ARTIFACT_PLAN.md`.
- The runtime additionally enforces the current artifact-level decision in
  `artifact_manifest.json`; see `VALIDATION_ARTIFACT_MANIFEST.md` for states
  and dependency handling.

## Execution stages

Each stage returns `NOT_RUN`, `PASSED`, `FAILED`, `NOT_APPLICABLE`,
`UNSUPPORTED`, or `EXECUTION_ERROR`. A blocked license/provenance/version is
reported as `UNSUPPORTED`; missing or checksum-failed files are
`EXECUTION_ERROR`. Parsing and PDF generation are reported separately.

The result includes:

- Overall status.
- Syntax, XSD, EN 16931, Peppol, XRechnung CIUS, XRechnung Extension,
  XRechnung CVD, XRechnung XSD, XRechnung EN 16931, code-list and profile
  stages.
- Detected syntax and profile.
- Exact artifact versions.
- Per-artifact runtime states, block reasons, executed artifact versions and
  pinned checksums.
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

The XML parser disables entities, DTD loading and network resolution. Before
an XSD or XSLT is opened, the manifest verifies exact identity, version, safe
path, checksum, provenance, license state and runtime-loaded dependencies.
Blocked artifacts are not opened or executed. Peppol rules are not executed
until a verified, redistributable package is available. Invoice XML cannot
select arbitrary schemas or resources.

## Limitations

- CII D16B XSD validation is implemented for the D16B package.
- Generic EN 16931 validation is not national-profile validation.
- CII D16B CreditNote is included in the KoSIT 3.0.2 ruleset and is covered by
  a checksum-governed modified derivative. This establishes identification and
  parsing coverage only; profile/XSD results remain blocked and are not a
  conformance claim.
- Profile-specific Peppol, Factur-X/ZUGFeRD and most national CIUS packages
  are not enabled. Factur-X/ZUGFeRD profile validation is blocked pending
  redistribution clearance; generic CII parsing does not apply its profile
  rules.
- A PDF signature, embedded file, extracted XML, identified profile, successful
  parse, profile validation and PDF/A-3 conformance are separate states.
  PDF/A-3 conformance remains `UNSUPPORTED`; no validator is executed.
