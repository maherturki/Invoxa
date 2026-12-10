# Validation Artifact Manifest

The centralized manifest is:

`backend/app/validation/artifact_manifest.json`

It records pinned runtime artifacts, source URLs, source tags/commits,
SHA-256 checksums, license status and supported document types.

The manifest is validated before artifact selection. Missing metadata, duplicate
IDs and escaping artifact paths are rejected. Runtime checksum verification
prevents missing or changed artifacts from producing successful validation.

No manifest entry causes a runtime download. Unsupported profiles remain
unsupported even if a similar artifact exists.
