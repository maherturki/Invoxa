# Phase 18 Validation Artifact Governance Report

## Decision

**GOVERNANCE IMPLEMENTED WITH LIMITATIONS**

## Architecture

The manifest is stored at
`backend/app/validation/artifact_manifest.json`.

It includes:

- 12 artifact entries.
- Unique IDs.
- Source/tag/commit metadata.
- SHA-256 checksums.
- License and redistribution status.
- Required engine.
- Supported document types.
- Dependencies.
- Verification dates.

The manifest loader rejects missing metadata, duplicate IDs and escaping paths.
SHA-256 verification reports missing and changed artifacts. Validation results
record manifest status, validation engine and executed artifact selections.

## Deterministic release selection

Generic UBL resolves to EN 16931 UBL 1.3.17.
Generic CII resolves to EN 16931 CII 1.3.17.
XRechnung CIUS resolves to the pinned 3.0.2/2026-08-31 configuration.
Unknown profiles do not resolve to an implicit latest release.

## Existing behavior preservation

No existing profile support was added or weakened:

- UBL/CII validation remains as implemented.
- XRechnung boundaries remain unchanged.
- Peppol remains unsupported for profile rules.
- Factur-X remains identification-only.
- FatturaPA and ebInterface remain unsupported at national XSD level.

## Integrity verification

The actual key XSLT/XSD paths were hashed and the manifest was populated with
those values. Runtime checks verify active XSLT/XSD files against declared
checksums before execution.

## Remaining licensing work

- OASIS UBL package notices.
- Peppol 3.1.0 build/license redistribution.
- Factur-X/ZUGFeRD package redistribution.
- FatturaPA and ebInterface package terms.
- SaxonCHE commercial/distribution implications.
