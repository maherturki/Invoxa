# Phase 45 - PDF/A-3 Verification and Hybrid Invoice Support

## Scope

Phase 45 extends incoming PDF inspection and keeps PDF/A-3 generation separate.

## Incoming PDF verification

- PDF signatures and malformed PDF structure are checked independently of attachment
  extraction.
- Embedded-file names, MIME metadata, `/AF` presence, and
  `/AFRelationship` values are reported.
- Embedded XML is extracted only when it is uniquely identified and well-formed.
- Factur-X/ZUGFeRD CII profile identifiers are identified through the existing
  profile-resolution pipeline.
- XML parsing and profile validation remain separate from PDF/A-3 conformance.
- Extracted XML SHA-256 checksums are reported.

## Independent PDF/A-3 validation

PDF/A-3 validation is implemented through a VeraPDF executable configured with
`VERAPDF_EXECUTABLE`. The validator runs locally with a timeout and temporary
files are removed after validation. VeraPDF XML output is parsed to require an
explicit PDF/A-3 profile and a compliant result.

Without a configured VeraPDF executable, PDF/A-3 status is `UNSUPPORTED`, with
an exact infrastructure reason. VeraPDF is not bundled in this repository, and
no PDF/A-3 conformance claim is made from PDF structure or metadata alone.

## Generation

PDF/A-3 generation remains blocked. The ordinary Chromium readable-PDF endpoint
is unchanged and is explicitly labeled `ordinary-readable-pdf`.

Requesting `{"output_format":"pdfa3"}` returns HTTP 501 rather than producing or
claiming PDF/A-3 output.

## Security

- Existing strict, entity-disabled XML parsing is preserved.
- Embedded attachment output remains limited and encrypted PDFs are rejected.
- Attachment names are sanitized before reporting.
- VeraPDF runs against a temporary local file with no network access from
  INVOXA.
- Session temporary files and validator temporary directories are cleaned up.
