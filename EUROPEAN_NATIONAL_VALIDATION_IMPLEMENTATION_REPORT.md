# European National Validation Implementation Report

## Package completed: cross-field and monetary consistency

INVOXA now executes independent cross-field and monetary consistency stages for
UBL and CII documents. The stage:

- identifies UBL invoice/credit-note line and CII included-line amounts;
- compares UBL line totals to `LegalMonetaryTotal/LineExtensionAmount`;
- reconciles payable totals against line total, allowances, charges, tax and prepaid amounts;
- reports exact rule IDs, XPath locations and source attribution;
- influences the overall result as `FAILED` when a local consistency mismatch is found.

This is a supplementary executable check, not EN 16931 or national conformance.
It does not replace XSD, Schematron, code-list or official profile validation.

## Test evidence

- Focused validation suite: `tests/unit/test_validation.py` passes.
- Official positive UBL and CII fixtures pass both consistency stages.
- Negative UBL and CII line-total mismatch cases fail with `INVOXA-MON-001`.
- Reconciliation reads document-level summaries, not line-level amounts, for both
  syntaxes; incomplete monetary inputs remain `NOT_RUN` instead of passing.
- Existing official and synthetic profile regressions remain in the validation suite.

## Implemented architecture stage states

The API now exposes:

- `cross_field_status`
- `monetary_consistency_status`

These complement existing syntax, XSD, EN 16931, country, profile, code-list,
signature, hybrid and PDF/A-3 stage fields.

## Remaining limitations

- Peppol and Factur-X/ZUGFeRD profile rules remain blocked by artifact/license status.
- FatturaPA official XSD/SdI rules remain unsupported.
- KSeF is XSD-only; business rules and code lists remain unsupported or not run.
- e-SLOG, ISDOC and other national profiles preserve partial-stage limitations.
- PDF/A-3 independent verification remains external and is not conflated with
  profile/hybrid conformance.

See `EUROPEAN_VALIDATION_IMPLEMENTATION_MATRIX.md` and `KNOWN_LIMITATIONS.md`
for the country/profile matrix and exact blockers.
