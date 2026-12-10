# INVOXA API

## Validation

`POST /api/conversions` performs XML syntax detection, parsing and validation
and returns `validation` for successfully recognized documents.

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

Each stage uses `NOT_RUN`, `PASSED`, `FAILED`, `NOT_APPLICABLE`,
`UNSUPPORTED`, or `EXECUTION_ERROR`.

Exact Peppol UBL profile identifiers produce `UNSUPPORTED` for the Peppol
stage until an officially sourced, licensed and pinned rules package is
bundled. Ordinary UBL and CII documents use `NOT_APPLICABLE` for the Peppol
stage. CII Peppol CII validation is not claimed.
