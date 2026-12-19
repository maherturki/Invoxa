# Validation Artifact Manifest

The enforced manifest is [artifact_manifest.json](../../backend/app/validation/artifact_manifest.json).
Manifest schema version 1.1 keeps the existing artifact, provenance, checksum,
license and blocked-release records, and adds explicit external dependency
records plus `runtime_dependencies` for files that are actually loaded together.

## Runtime states

The resolver determines each artifact's state from the manifest and files on
disk; a manifest entry marked `VERIFIED` alone does not make it executable:

- `AVAILABLE`: identity, pinned version/path, source and license evidence,
  required license notice, checksum, and runtime dependencies passed.
- `BLOCKED_LICENSE_REVIEW`: license, commercial-use or redistribution status
  is not cleared.
- `BLOCKED_MISSING_PROVENANCE`: source revision, license evidence or required
  dependency metadata is missing or inconsistent.
- `BLOCKED_CHECKSUM_FAILURE`: the runtime checksum differs from the pinned
  SHA-256 or checksum evidence is unverified.
- `BLOCKED_MISSING_ARTIFACT`: a registered runtime file is absent or unreadable.
- `UNSUPPORTED_VERSION`: the requested release is not the exact pinned version
  or the release is explicitly unsupported.
- `DISABLED`: an artifact is deprecated or marked incompatible.

Only `AVAILABLE` artifacts can be opened by XSD or XSLT validators. Release
selection is exact and deterministic; a blocked or unknown version is not
replaced with the nearest older release. Blocked releases are not eligible for
runtime selection.

Artifact paths must be relative to the validation artifact root. Absolute
paths, drive-qualified paths, traversal, and symlinks resolving outside that
root are rejected. The runtime verifies the expected identity, version, path,
manifest checksum, source revision, license notice, and checksum before
loading an artifact. Runtime-loaded XSD dependencies are independently
verified first. Schematron dependencies that are only validation-stage or
build provenance are recorded but are not loaded as runtime files; external
dependency entries retain the provenance and license decision for those
bundled sources.

## API traceability

Validation results distinguish manifest structure from artifact eligibility:
`manifest_status` reports manifest integrity, while `artifact_states` and
`artifact_block_reasons` report per-artifact runtime eligibility. A blocked
artifact used by a requested validation stage produces an explicit `UNSUPPORTED`
or `EXECUTION_ERROR` stage and a finding containing the state and reason.
Parsing and PDF-generation results remain independent.

`executed_artifacts` contains only completed validators, keyed by manifest ID
with the exact version. `artifact_checksums` exposes SHA-256 values for
available artifacts so executed entries can be traced to the pinned content.
An identified profile is not a compliance result.

No manifest entry causes a runtime download. Unsupported profiles remain
unsupported even if a similar artifact exists. The manifest and companion
license/provenance register document currently blocked artifacts and the
evidence still required to enable them.
