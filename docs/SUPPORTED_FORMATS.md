# Supported Formats

The registry is centralized in `backend/app/profiles/registry.py`. Statuses are never inferred from recognition alone.

## Partially implemented

| Jurisdiction | Syntax | Parser | Exact limitation |
|---|---|---|---|
| Cross-border | UBL 2.1 / EN 16931 | UBL | Detection and source-preserving parsing implemented; official XSD/Schematron artifacts are not bundled |
| Cross-border | UN/CEFACT CII / EN 16931 | CII | Detection and basic source-preserving parsing implemented; official validation artifacts are not bundled |
| Cross-border | Peppol BIS Billing 3.0 | UBL | Detection only in the registry; no profile-specific conformance suite |
| Germany | XRechnung UBL/CII | UBL/CII | Detection and basic syntax parsing; no official XSD/Schematron validation |
| Germany | ZUGFeRD | CII | Detection and basic CII parsing; profile versions and official artifacts not integrated |
| France | Factur-X | CII | Detection and basic CII parsing; profile versions and official artifacts not integrated |
| Italy | FatturaPA FPR12/FPA12 | FatturaPA | Detection and basic field extraction; official XSD validation not bundled |

## Planned

Netherlands NLCIUS/SI-UBL, Poland KSeF/FA(3), Spain Facturae, Austria ebInterface, Romania RO e-Factura/RO_CIUS, Denmark OIOUBL, Norway EHF, Finland Finvoice/TEAPPSXML, Sweden Peppol/Svefaktura, Portugal CIUS-PT, Czechia ISDOC, Slovenia e-SLOG, Croatia HR CIUS/eRačun, and the remaining EU jurisdiction ecosystems remain planned until official specifications, fixtures and implementation tests are available.
