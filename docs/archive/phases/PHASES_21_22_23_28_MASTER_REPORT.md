# Phases 21, 22, 23 and 28 Master Report

## Executive summary

- Phase 21: blocked profile validation; exact Factur-X 1.10/ZUGFeRD 2.6 identifiers and block reasons added.
- Phase 22: implemented KSeF FA(3) `1-0E` detection, parser and pinned XSD validation.
- Phase 23: blocked by source/provenance; Facturae root/namespace identification and unsupported stages were added.
- Phase 28: blocked by source/artifact evidence; no CIUS-PT runtime claims or identifiers were invented.

## Exact releases

| Phase | Release/evidence |
|---|---|
| 21 | Factur-X 1.10.0 / ZUGFeRD 2.6, release 2026-12-08, effective 2027-01-04, D25A-1 |
| 22 | FA(3) `1-0E`, namespace 2025-06-25/13775, KSeF API tag `2.11.0` |
| 23 | Exact current official package unverified |
| 28 | Exact official CIUS-PT release unverified |

## Commits

- Phase 21: `c22e47eff03050493f4f9f7a36f4d8715191d75c`
- Phase 22: `8f04ef205f27b9908e21c3a200e16665b3cac56e`
- Phase 23: `de9fd107791fdffc1d357bc1d4e7fc610e5a5d01`
- Phase 28: pending

## Phase 22 artifact hashes

- Main FA(3) XSD: `ADCFBB10CF0D4D7537DD18D3E86440F2F092F8DCE6BAD68E77A8F191A2C10709`
- Structures XSD: `CB08348374598E1E716E086C40D740390FB9E1BFA3ABA1F4EC4CBA0E1EF6D60F`
- Elementary types XSD: `8DAF4D3771DE200B26B697294CC906A2ADD3DE9ACFBBD97F4B1BD4FC0E5ECB2F`
- Country codes XSD: `1D41A1B3184188F2D20A51D3AFDE26204DDA182EC5DACF018204DCC9870DC644`
- Official positive fixture: `5FEC107E5415C91B357C89A523EC433E75A4D55DFB872B383B5964C7D8896D20`

## API and frontend

KSeF, Facturae and Factur-X block/status fields were added to the existing Pydantic and TypeScript schemas. All five locales were updated.

## Testing

- Full backend suite passed after all phases.
- Backend Ruff passed.
- Frontend ESLint, Vitest and production build passed.
- `pip check` passed.
- Live KSeF API health/conversion smoke passed.

No KSeF submission, FACe submission or signature validity is implemented.
