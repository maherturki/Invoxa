# INVOXA Phases 29-32 Master Report

## Implemented and Blocked Matrix

| Phase | Format | Result |
|---|---|---|
| 29 | Czech ISDOC 6.0.2 | Implemented with limitations |
| 30 | Slovenia e-SLOG 2.0 | Implemented with limitations |
| 31 | Croatia Fiscalization 2.0/eRačun | Blocked by missing official artifacts |
| 32 | Romania RO_CIUS/e-Factura | Implemented exact UBL identification; national validation blocked |

## Romania Scope

Phase 32 recognizes RO_CIUS 1.0.1 UBL documents and preserves a clear boundary around ANAF submission and acceptance. The implementation does not represent identification as full Romanian validation.

## Common Boundary

Detection and generic parsing are kept separate from legal/authority acceptance. Government portals, OAuth credentials, electronic signatures, tax-report submission and receipt polling are not implemented.
