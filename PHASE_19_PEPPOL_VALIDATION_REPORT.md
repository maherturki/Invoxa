# Phase 19 Peppol Validation Report

## Decision

**IMPLEMENTATION BLOCKED — LICENSING OR ARTIFACT EVIDENCE**

## Release verification

Peppol BIS Billing 3.1.0 was verified at tag `3.1.0`, commit
`35f81dfd97a01043af84e4c546686fd6ff824877`.

## Licensing gate

The official repository does not expose a clear LICENSE or NOTICE file
establishing redistribution and commercial-use permission for the validation
rules/build package. No official redistributable XSLT package with a verified
checksum and clear license was established.

## Runtime decision

- No Peppol Schematron or XSLT was bundled.
- Existing exact profile identification remains implemented.
- Peppol validation is explicitly blocked/unsupported.
- The API exposes `peppol_block_reason`.

## Fixture status

Three official 3.1.0 repository examples are retained byte-for-byte and
checksum-tested. They are examples, not positive conformance proof.

## Remaining work

Requires written or machine-readable licensing/redistribution evidence, a
verified official XSLT/build package or a legally usable source build process,
official positive/negative fixtures and exact runtime compatibility tests.
