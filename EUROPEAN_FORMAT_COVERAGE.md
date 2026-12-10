# European Format Coverage

## Definitive capability matrix

| Capability | UBL 2.1 | CII D16B | EN 16931 | XRechnung 3.0.2 | Peppol 3.1.0 | Factur-X/ZUGFeRD | FatturaPA | ebInterface 6.1 |
|---|---|---|---|---|---|---|---|---|
| Identification | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED |
| Parsing | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | PARTIAL, CII only | SUPPORTED | SUPPORTED |
| Source preservation | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | PARTIAL | SUPPORTED | SUPPORTED |
| XSD | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | UBL XSD only | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED |
| EN 16931 | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED | Generic stage independent | UNSUPPORTED | NOT_APPLICABLE | NOT_APPLICABLE |
| Profile validation | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | PARTIAL/EXACT combinations | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED |
| PDF | SUPPORTED | SUPPORTED | SUPPORTED | SUPPORTED generically | SUPPORTED generically | SUPPORTED generically | SUPPORTED generically | SUPPORTED generically |
| PDF/A-3 | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | UNSUPPORTED | NOT_APPLICABLE | NOT_APPLICABLE |

XRechnung support is limited to:

- UBL Invoice and CreditNote CIUS.
- CII D16B Invoice CIUS.
- UBL Invoice Extension.
- CII and CVD combinations remain unsupported or unverified.

Peppol validation is UBL-only and currently unsupported. Exact Profile 01 and
Profile 02 identification is implemented.

Factur-X/ZUGFeRD provides exact profile and attachment identification only.
Profile rules and PDF/A-3 remain unsupported.

## Detailed inventories

- [Country inventory](EUROPEAN_COUNTRY_COVERAGE_INVENTORY.md)
- [Format and profile catalog](EUROPEAN_FORMAT_PROFILE_CATALOG.md)
- [Validation artifact catalog](EUROPEAN_VALIDATION_ARTIFACT_CATALOG.md)
- [Language and localization matrix](EUROPEAN_LANGUAGE_LOCALIZATION_MATRIX.md)
- [Expansion roadmap](EUROPEAN_EXPANSION_ROADMAP.md)
- [Architecture gap analysis](EUROPEAN_ARCHITECTURE_GAP_ANALYSIS.md)
