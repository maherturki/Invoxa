# INVOXA API

## Validation

`POST /api/conversions` performs XML syntax detection, parsing and validation
and returns `validation` for successfully recognized documents. The top-level
`validation_status` describes conversion/parsing outcome only; it is not a
standards-compliance claim. Use `validation.overall_status` and its individual
stage statuses for validation outcomes.

`GET /api/conversions/{session_id}/validation` returns the session-isolated
validation result.

The validation object includes:

- `syntax_status`
- `xsd_status`
- `en16931_status`
- `peppol_status`
- `xrechnung_status`
- `xrechnung_extension_status`
- `xrechnung_cvd_status`
- `code_list_status`
- `profile_status`
- `manifest_status`
- `artifact_states` and `artifact_block_reasons`
- `executed_artifacts` and `artifact_checksums`

Each stage uses `NOT_RUN`, `PASSED`, `FAILED`, `NOT_APPLICABLE`,
`UNSUPPORTED`, or `EXECUTION_ERROR`.

Artifact runtime states are `AVAILABLE`, `BLOCKED_LICENSE_REVIEW`,
`BLOCKED_MISSING_PROVENANCE`, `BLOCKED_CHECKSUM_FAILURE`,
`BLOCKED_MISSING_ARTIFACT`, `UNSUPPORTED_VERSION`, or `DISABLED`. The
manifest status reports manifest integrity only; artifact eligibility is
reported separately. If a stage requires a blocked artifact, its stage status
is `UNSUPPORTED` for unresolved licensing/provenance/version or
`EXECUTION_ERROR` for a missing or checksum-failed file, with the reason in
`errors`. These outcomes do not change parsing or PDF-generation results.

`executed_artifacts` lists only validators that completed rule/schema
execution, keyed by manifest artifact ID and exact version.
`artifact_checksums` carries SHA-256 values for available artifacts, allowing
the selected validator version to be traced to its pinned file. A blocked or
unknown release is never replaced with an older release.

Current gates include OASIS UBL 2.1 XSDs, KoSIT XRechnung CIUS/XSD artifacts,
and blocked Peppol/Factur-X profile releases. CII D16B, KSeF FA(3),
ISDOC and SI-UBL/NLCIUS artifacts remain independently governed and do not
inherit unrelated format outcomes.

Exact Peppol UBL profile identifiers produce `UNSUPPORTED` for the Peppol
stage until an officially sourced, licensed and pinned rules package is
bundled. Ordinary UBL and CII documents use `NOT_APPLICABLE` for the Peppol
stage. CII Peppol CII validation is not claimed.

Peppol identification exposes `peppol_profile`, `peppol_release`, and
`peppol_document_type`. `peppol_validation_status` remains `UNSUPPORTED`
until redistribution-cleared official rules are bundled.

XRechnung CIUS supports UBL Invoice, UBL CreditNote and CII D16B Invoice.
CII D16B CreditNote is `UNSUPPORTED` until an authoritative fixture and
scenario test verify it. XRechnung Extension is UBL-Invoice-only. CVD is
identified but unsupported.

National format fields include `fatturapa_status`,
`fatturapa_profile`, `ebinterface_status`, and `ebinterface_version`.
They remain `UNSUPPORTED` until redistributable official XSD packages are
bundled and tested.

Factur-X/ZUGFeRD adds independent `facturx_status`,
`facturx_profile`, `facturx_validation_status`, `zugferd_status`, and
`pdfa3_status` fields. Identification and embedded XML extraction do not imply
profile validation or PDF/A-3 conformance. The profile-validation and PDF/A-3
statuses remain unsupported until pinned official, redistributable artifacts
and a PDF/A validator are available.
