# Existing Formats and Profiles Inventory

**Evidence date:** 2026-12-10

This inventory is based on runtime code, tests and artifact manifests. It includes capabilities outside the 15 target countries and distinguishes working, partial and unreachable implementations.

| Country / jurisdiction | Format | Profile | Version | Detection | Parsing | Validation | PDF rendering | Tests | Current status |
|---|---|---|---|---|---|---|---|---|---|
| Cross-border | UBL XML | Generic | 2.1 | Yes | Yes | UBL 2.1 Invoice/CreditNote XSD; EN 16931 Schematron only when identified | Yes | Unit/fixture | IMPLEMENTED WITH LIMITATIONS |
| Cross-border | UN/CEFACT CII | Generic | D16B | Yes | Yes | D16B XSD; EN 16931 Schematron only when identified | Yes | Unit/fixture | IMPLEMENTED WITH LIMITATIONS |
| Cross-border | EN 16931 UBL | EN 16931 | 1.3.17 validation release | Yes | Yes | Generic XSD and Schematron | Yes | Official fixtures | IMPLEMENTED WITH LIMITATIONS |
| Cross-border | EN 16931 CII | EN 16931 | D16B/1.3.17 | Yes | Yes | D16B XSD and Schematron | Yes | Official fixture | IMPLEMENTED WITH LIMITATIONS |
| Cross-border | Peppol BIS Billing | Profile 01/Profile 02 | 3.0; fixture 3.1.0 | Yes exact identifiers | Generic UBL only | UBL XSD; profile blocked | Yes generic | Official fixture checksums | IDENTIFICATION ONLY |
| Cross-border/France-Germany | Factur-X/ZUGFeRD CII | MINIMUM, BASIC WL, BASIC, EN 16931, EXTENDED | Factur-X 1.10/ZUGFeRD 2.6 | Yes exact attached/profile IDs | Partial CII | None; release blocked | Generic CII PDF only | Identification/fixture | IDENTIFICATION ONLY |
| Germany | XRechnung UBL | CIUS, Extension, CVD | 3.0.2 | Yes exact identifiers | Yes | Pinned artifacts exist; CIUS/XSD blocked by license clearance | Yes | Official/synthetic unit tests | IDENTIFIED; VALIDATION BLOCKED |
| Germany | XRechnung CII | CIUS/Extension/CVD | 3.0.2 | Yes exact identifiers | Yes | Pinned artifacts exist; CIUS/XSD blocked by license clearance | Yes | Official/synthetic; CN explicit gap | IDENTIFIED; VALIDATION BLOCKED |
| Italy | FatturaPA XML | FPA12/FPR12 | 1.2 | Yes | Yes | None | Yes | Official fixtures/unit tests | IMPLEMENTED WITH LIMITATIONS |
| Austria | ebInterface | ebInterface 6.1 | 6.1 | Yes | Yes | None | Yes | Unit fixture | IMPLEMENTED WITH LIMITATIONS |
| Austria | ebInterface older | 6.0 | 6.0 | Yes | No | None | No | Unit test | IDENTIFICATION ONLY |
| Poland | KSeF FA(3) | FA (3) | 1-0E | Yes namespace/header | Yes | Official main/structure/country-code XSD | Yes | Unit/fixture | IMPLEMENTED WITH LIMITATIONS |
| Netherlands | SI-UBL/NLCIUS UBL | NLCIUS; G-account | 2.0.3.14 | Yes exact customization | Yes generic UBL | SI-UBL/NLCIUS/G-account XSLT | Yes | Official fixtures | IMPLEMENTED WITH LIMITATIONS |
| Netherlands | NLCIUS-CII | NLCIUS/g-account | 1.0.3.14 | Yes exact guideline | Yes generic CII | CII NLCIUS XSLT | Yes | Unit/fixture | IMPLEMENTED WITH LIMITATIONS |
| Spain | Facturae | National Facturae | Namespace/version recognized only | Yes namespace/root | No | Blocked/sources unverified | No | Detection only | IDENTIFICATION ONLY |
| France | Factur-X/ZUGFeRD CII | Profile IDs | 1.10/2.6 | Yes | Partial | None | Generic only | Unit/fixtures | IDENTIFICATION ONLY |
| Belgium/Luxembourg/Ireland/Latvia/Slovakia/Greece/Cyprus/etc. | Peppol BIS Billing UBL | Peppol 3.0 | 3.0/3.1.0 | Yes exact | Generic UBL | OASIS UBL XSD blocked; generic EN rules may run; Peppol rules blocked | Yes generic | Generic/unit fixtures | IDENTIFICATION ONLY |
| Denmark | OIOUBL | — | — | No runtime code | No | No | No | No | NOT IMPLEMENTED |
| Finland | Finvoice/TEAPPSXML | — | — | No runtime code | No | No | No | No | NOT IMPLEMENTED |
| Norway | EHF | — | — | Generic UBL is not country-aware | Generic UBL only | Generic only | Generic PDF | None | NOT IMPLEMENTED |
| Czechia | ISDOC | — | — | No runtime code | No | No | No | No | NOT IMPLEMENTED |
| Slovenia | e-SLOG | 2.0 | — | No runtime code | No | No | No | No | NOT IMPLEMENTED |
| Croatia | Croatian CIUS/eRačun | — | — | No runtime code | No | No | No | No | NOT IMPLEMENTED |
| Romania | RO_CIUS | 1.0.1 | — | No runtime code | No | No | No | No | NOT IMPLEMENTED |
| Portugal | CIUS-PT | — | — | No runtime code | No | No | No; blocked release | None | NOT IMPLEMENTED |

## Generic capabilities preserved

- UBL Invoice and CreditNote parse through the same adapter; the normalized model identifies their document types, captures UBL billing references and delivery data, and retains explicit currency attributes on total amounts.
- CII retains the source TypeCode, maps recognized UN/EDIFACT document types, and captures invoice-reference and header delivery information where present.
- FatturaPA preserves TipoDocumento and linked invoice references; KSeF maps correction codes/reasons/period and preceding-invoice identifiers; ISDOC maps original-document and line-reference links; e-SLOG retains BGM type codes; ebInterface retains cancellation references.
- Normalized responses now distinguish document type from source type code, preserve typed preceding-invoice references and source-described currency amounts, and retain additional context on unmapped fields. This is data normalization only and does not expand validation or national-profile compliance.
- PDF rendering is available after successful parsing in every reachable parser adapter.
- Unmapped source fields are preserved as structured label/value/source-path records by UBL, CII, FatturaPA, ebInterface and KSeF in different scopes.
- The profile registry also contains planned countries and formats; planned entries are not runtime capabilities.

## Reachability and overlap risks

- `PLANNED_COUNTRY_FORMATS` in the profile registry is planning metadata, not implemented support.
- Generic UBL `CustomizationID = urn:cen.eu:en16931:2017` is detected as EN 16931 before a country-specific profile can be distinguished.
- Factur-X and ZUGFeRD share CII namespaces and guideline IDs; PDF/A-3B container metadata and source XML embedding are implemented, while profile conformance and independent hybrid validation remain unsupported.
- The CII NLCIUS implementation uses CII syntax but some XSLT/release expectations remain distinct from UBL.
- FatturaPA and KSeF are correctly dispatched as separate syntaxes rather than generic UBL/CII.
