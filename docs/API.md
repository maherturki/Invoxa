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

The KoSIT XRechnung 3.0.2 bundle contains UBL and CII D16B rules for Invoice
and CreditNote, including Extension and CVD checks. INVOXA identifies and
generically parses these syntax/document-type combinations, but the KoSIT
validation stages remain blocked by unresolved commercial-use/redistribution
clearance. The separately licensed CEN EN 16931 1.3.16 stage runs independently.
Responses expose `xrechnung_xsd_status`, `xrechnung_en16931_status`,
`xrechnung_cius_status`, `xrechnung_extension_status` and
`xrechnung_cvd_status`; `xrechnung_status` remains the aggregate CIUS result.
Artifact-specific block reasons remain available in `artifact_block_reasons`.

National format fields include `fatturapa_status`,
`fatturapa_profile`, `ebinterface_status`, and `ebinterface_version`.
They remain `UNSUPPORTED` until redistributable official XSD packages are
bundled and tested.

Factur-X/ZUGFeRD adds independent `facturx_status`,
`facturx_profile`, `facturx_validation_status`, `zugferd_status`, and
`pdfa3_status` fields. The guideline ID identifies a profile family but does
not establish the document release; the current official Factur-X 1.10 /
ZUGFeRD 2.6 release uses CII D25A-1. Profile-specific validation remains
blocked because its package terms do not establish redistribution clearance.
Generic CII parsing is not profile validation.

Detection responses separately expose `pdf_received`, `hybrid_pdf` (an
embedded file was found), `embedded_xml_detected` (an XML-named or XML-MIME
attachment was found), `embedded_xml_extracted`, `identified_profile` and
`successfully_parsed`. `pdfa3_status` is `UNSUPPORTED` for PDF input because
the runtime has no PDF/A-3 validator; embedded XML is not evidence of
PDF/A-3 conformance. Profile validation status is `NOT_RUN` when parsing did
not reach validation.
