# European Architecture Gap Analysis

**Evidence date:** 2026-12-10

## Existing strengths

- Shared secure XML parser.
- Separate UBL and CII parser modules.
- Normalized Decimal-based invoice model.
- Independent validation stages.
- Session-isolated temporary conversion storage.
- XSD and SaxonCHE execution for selected profiles.
- Five-locale frontend message architecture.

## Gaps

1. Format/profile selection is partly split across the detector and validation
   service rather than expressed in a versioned registry.
2. Artifact checksums are not consistently recorded or checked at runtime.
3. Generic EN 16931 and profile validation findings are combined in one result
   list even when source stages are independent.
4. The format/profile registry does not expose all national capability stages.
5. PDF and PDF/A-3 capability are not represented consistently.
6. CreditNote support is not a universal capability across all CII profiles.
7. Historical effective-date selection is not implemented.
8. Font and locale coverage are not represented in a machine-readable registry.
9. The frontend displays many stage fields but lacks a complete locale-key
   completeness test in CI.

## Recommended changes, future phases only

1. Add a versioned artifact manifest with source, commit/tag, checksum and license.
2. Extract profile identification into a separate pure detection module.
3. Add stage-specific finding collections rather than only global error/warning arrays.
4. Represent document type and profile/version in a registry entry.
5. Add effective-date and release-selection metadata.
6. Add font metadata and locale completeness checks.
7. Keep session storage process-local until demonstrated scale requires change.

No large refactor is recommended for the current release.
