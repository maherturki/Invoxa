# Phases 24–27 Master Report

## Executive summary

- **Phase 24 — Denmark:** Documentation only. OIOUBL 2.1 remains production in the official guidance, but OIOUBL 3.0 was cancelled and the official artifact package could not be reached/pinned. Commit `09102d732fe3c9adb69ec41aee0a208c1fe58509`.
- **Phase 25 — Norway:** Documentation only. EHF is UBL/Peppol-based and no independent EHF runtime stage was added. Commit `efe13ababd3cd8539a082076c9e32439a5081fd4`.
- **Phase 26 — Finland:** Blocked. Finvoice 3.0 and TEAPPSXML 3.0 are distinct formats, but exact redistributable package/fixture/license evidence was not established. Commit `51c6ce2751f9d39b059b67b69fe283940f435e75`.
- **Phase 27 — Sweden:** Documented only. SFTI recommends Peppol BIS e-handel; Svefaktura 1.0 remains legacy and unsupported. Commit `0e39f08...`.

## Country capability matrix

| Country | Current status | Parsing | XSD | EN 16931 | National rules | Legacy |
|---|---|---|---|---|---|---|
| Denmark | OIOUBL 2.1 production; OIOUBL 3.0 cancelled | Not implemented | Blocked | Not claimed | OIOUBL package unpinned | OIOUBL 3.0 not retained |
| Norway | EHF is UBL/Peppol-based | Generic UBL only | Generic Peppol blocked | Existing generic stage only | No independent EHF stage | N/A |
| Finland | Finvoice 3.0 and TEAPPSXML 3.0 | Not implemented | Blocked | Not claimed | Blocked | Older Finvoice versions unsupported |
| Sweden | Peppol BIS Billing 3 recommended | Generic UBL/Peppol identification | Existing generic stage only | Existing generic stage only | No fake Swedish stage | Svefaktura 1.0 documented only |

## Official sources

- NemHandel OIOUBL documentation and cancellation notice.
- DFØ and anskaffelser.dev EHF/Post-Award documentation.
- Finance Finland Finvoice 3.0 documentation and mapping.
- Tieto TEAPPSXML 3.0 documentation and XSD link.
- SFTI Swedish Peppol BIS guidance.
- OpenPeppol/Peppol BIS Billing 3.0 documentation.

## Test results

- Full backend pytest suite: passed, 100 tests.
- Backend Ruff: passed.
- `pip check`: passed.
- Frontend ESLint: passed.
- Frontend Vitest: 18 tests passed.
- Frontend production build: passed.

## Git commits

- Phase 24: `09102d732fe3c9adb69ec41aee0a208c1fe58509`
- Phase 25: `efe13ababd3cd8539a082076c9e32439a5081fd4`
- Phase 26: `51c6ce2751f9d39b059b67b69fe283940f435e75`
- Phase 27: final short commit hash `0e39f08` (full hash recorded after final commit verification)

## Remaining limitations

No phase added speculative runtime support. Existing Peppol, UBL, CII and other national implementations remain unchanged.
