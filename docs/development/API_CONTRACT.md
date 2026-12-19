# API Contract

## Health endpoint

`GET /health`

Response:

```json
{"status": "ok"}
```

No secrets or environment details are exposed.

## Conversion endpoints

### Create conversion

`POST /api/conversions`

Send multipart field `file`. The response contains:

- `session_id`
- detection evidence, including `parser_adapter`, `capability_status`, and
  `validation_level`, and `validation_capability`
- normalized source-preserving invoice data
- validation status and findings

The normalized `invoice` object includes `document_type` (invoice, credit
note, debit note, correction, cancellation, reversal, pro forma, advance,
self-billed, other, or unknown), the original
`source_document_type_code`/`source_document_type_description`, and the
legacy `invoice_type` field. Source codes are not replaced by normalized
labels. `preceding_invoice_references`, `document_references`, delivery
details, line-level preceding-document references, and explicitly
currency-qualified source amounts are returned when found. `unmapped_fields`
retain source labels, values, paths and available context.
Correction-specific KSeF values include the correction reason/type/period,
corrected invoice number, and source identifiers from linked invoices.

These are extraction semantics, not validation outcomes. A normalized
`credit_note` or `correction` classification does not establish that the
document conforms to a country profile or is legally compliant. Monetary
values remain decimal strings in JSON; consumers should parse them as decimal
values, not binary floating-point numbers.

Capability values describe detection/parsing/PDF test coverage only.
`validation_level` is currently `NOT_VALIDATED` for every parsed document:
successful extraction is not XSD, EN 16931, Peppol, or national-profile
validation. Findings explicitly report when official validation was not run.
The legacy `validation_status` field remains for compatibility and is not a
compliance verdict.

`validation_status` distinguishes `valid`, `valid_with_warnings`,
`partially_validated`, `validation_unsupported`, `validation_failed`,
`unsupported_format`, and `parsing_failed`. `valid` is reserved for a passed
result with applicable mandatory checks completed; partial or unavailable
checks must not be represented as fully validated.

`validation_capability` reports whether a runtime validation stage is
implemented. It is independent of parsing and starts as `NOT_IMPLEMENTED`.

For successful UBL/CII parsing, conversion responses include:

- `validation.overall_status`
- `validation.syntax_status`
- `validation.xsd_status`
- `validation.en16931_status`
- `validation.cross_field_status`
- `validation.monetary_consistency_status`
- `validation.hybrid_consistency_status`
- `validation.peppol_status`
- `validation.peppol_profile`
- `validation.peppol_validation_status`
- `validation.peppol_release`
- `validation.peppol_artifact_version`
- `validation.peppol_code_list_status`
- `validation.peppol_document_type`
- `validation.country_specific_status`
- `validation.country_specific_country`
- `validation.country_specific_scope`
- `validation.xrechnung_status`
- `validation.xrechnung_extension_status`
- `validation.xrechnung_cvd_status`
- `validation.fatturapa_status`
- `validation.fatturapa_profile`
- `validation.fatturapa_business_rule_status`
- `validation.fatturapa_code_list_status`
- `validation.ebinterface_status`
- `validation.ebinterface_version`
- `validation.facturx_status`
- `validation.facturx_profile`
- `validation.facturx_validation_status`
- `validation.zugferd_status`
- `validation.pdfa3_status`
- `validation.facturae_xsd_status`
- `validation.facturae_business_rule_status`
- `validation.facturae_code_list_status`
- `validation.facturae_signature_status`
- `validation.code_list_status`
- `validation.profile_status`
- `validation.detected_syntax`
- `validation.detected_profile`
- `validation.artifact_versions`
- `validation.validation_timestamp`
- `validation.errors`
- `validation.warnings`
- `validation.informational`

The validation endpoint is:

`GET /api/conversions/{session_id}/validation`

### Read conversion

`GET /api/conversions/{session_id}`

### Generate PDF

`POST /api/conversions/{session_id}/pdf`

JSON body:

```json
{"language":"en"}
```

Returns real PDF bytes as `application/pdf` with `no-store` cache headers.
Supported presentation languages are `en`, `fr`, `de`, `it`, and `nl`; these
translate static labels only. Unsupported languages return 422, expired
sessions return 404, and rendering timeouts return 504.

### Delete conversion

`DELETE /api/conversions/{session_id}`

All conversion responses are temporary and expire after the configured session TTL.
