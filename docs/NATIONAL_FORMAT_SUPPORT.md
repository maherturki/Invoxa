# National e-Invoicing Support Assessment

## Selected priority formats

1. **Italy — FatturaPA 1.2**
   - Existing parser and PDF coverage are already implemented.
   - As of 2026-12-12, technical-spec release 1.4 / XSD 1.2.3 applies
     through 2027-01-10. Release 1.5 / XSD 1.2.4 is published for use from
     2027-01-11.
   - FPA12 means invoice to public administration; FPR12 means invoice to
     private recipients. They are `versione` transmission-format values, not
     separate XML namespaces; both use the v1.2 namespace.
   - The source page does not establish a clear redistribution license for the
     XSD package. Code-list checks cover verified enumerations from XSD 1.2.3,
     but XSD execution and complete FatturaPA/SdI business-rule validation
     remain unsupported pending terms and an executable rule package.

2. **Austria — ebInterface 6.1**
   - Existing parser and PDF coverage are already implemented.
   - The official XSD is published by AUSTRIAPRO/WKO.
   - Master commit `f7e4e4ec8778b7da2bc3468ed976a396fa8b6b29` was identified.
   - The repository does not provide a clear license/NOTICE file in the audited
     path, so XSD redistribution remains unsupported until that notice is
     verified.

## Czech ISDOC

ISDOC 6.0.2 is implemented with dedicated detection and parsing, and standard
and signed-structural XSD validation. Schematron execution, cryptographic
signature verification and ISDOC.PDF extraction remain unsupported.

## Deferred candidates

| Candidate | Reason for deferral |
|---|---|
| Spain Facturae | Exact artifact package and redistribution terms need authoritative confirmation. |
| Netherlands NLCIUS/SI-UBL | Official profile and machine-readable release packages are not fully pinned. |
| Denmark OIOUBL | OIOUBL version, XSD and rule release require an exact authority-confirmed package. |
| Norway EHF | National package and release are not established as a separate verified runtime artifact. |
| Finland Finvoice/TEAPPSXML | Exact schema and redistribution package require verification. |
| Sweden Svefaktura | Current applicability and official validator package are not established. |
| Portugal CIUS-PT | Exact official CIUS artifact package and license remain unverified. |
| Czech Republic ISDOC | Official package exists, but redistribution terms and parser/fixture coverage need more work. |
| Slovenia e-SLOG | Official machine-readable package and exact release remain unverified. |
| Croatia HR CIUS/eRačun | Generic UBL parsing/PDF support only; exact CIUS identifier, KPD release, XSD/Schematron package and authoritative fixtures remain unestablished. |
| Romania RO_CIUS/RO e-Factura | Exact UBL identifier 1.0.1 is detected for Invoice/CreditNote and generic UBL parsing/PDF works; national XSD/Schematron/code lists remain blocked pending official redistributable artifacts and fixtures. |

## Ranking

Both selected formats rank first because:

- Their syntax parsers already exist and are tested.
- Official XML examples and/or official XSD sources are available.
- The normalized model preserves original values and unmapped fields.
- Implementation reuse is substantially higher than for new XML syntaxes.
- They provide practical Austrian and Italian coverage.

National executable validation is not claimed while redistribution and exact
artifact provenance remain incomplete.
