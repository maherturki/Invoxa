# Poland FA(3) Artifact Provenance

## Official source

- KSeF API repository: `CIRFMF/ksef-api`
- Tag: `2.11.0`
- Commit: `2db2e8a6bd7f658063003608919c942ae77e1c27`
- License: MIT
- Copyright: `2025 Ministerstwo Finansów`

## Runtime artifacts

| Artifact | SHA-256 |
|---|---|
| `schemat_FA(3)_v1-0E.xsd` | `ADCFBB10CF0D4D7537DD18D3E86440F2F092F8DCE6BAD68E77A8F191A2C10709` |
| `StrukturyDanych_v10-0E.xsd` | `CB08348374598E1E716E086C40D740390FB9E1BFA3ABA1F4EC4CBA0E1EF6D60F` |
| `ElementarneTypyDanych_v10-0E.xsd` | `8DAF4D3771DE200B26B697294CC906A2ADD3DE9ACFBBD97F4B1BD4FC0E5ECB2F` |
| `KodyKrajow_v10-0E.xsd` | `1D41A1B3184188F2D20A51D3AFDE26204DDA182EC5DACF018204DCC9870DC644` |

## Offline validation scope

- The main and supplemental XSD files are MIT-licensed and redistributable under the pinned repository license.
- FA(3) country, currency, payment, document-type, correction, tax-rate, GTU and transport code lists are sourced from the pinned XSD artifacts and validated independently by the offline code-list stage.
- Reproducible offline business rules are limited to correction document requirements: correction variant, correction type `1`/`2`/`3`, at least one corrected-invoice reference, and an external or KSeF corrected-invoice identifier.
- No authentication, submission, UPO, government status, or acceptance behavior is implemented or simulated.
