# Validation Release Management

Release selection is explicit and profile-aware.

- UBL generic/EN 16931 uses EN 16931 1.3.17 UBL.
- CII generic/EN 16931 uses EN 16931 1.3.17 CII.
- XRechnung CIUS uses the KoSIT 3.0.2/2026-08-31 configuration.
- Peppol, Factur-X and FatturaPA/ebInterface national validation are not selected
  as successful validation releases unless separately implemented and licensed.

The latest release is never selected implicitly. Historical or future releases
must be added to the manifest with exact dependencies and effective dates.
