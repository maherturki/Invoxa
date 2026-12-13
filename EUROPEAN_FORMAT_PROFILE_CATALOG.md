# European Format and Profile Catalog

**Evidence date:** 2026-12-10

## Shared standards

| Format/profile | Country scope | Syntax/underlying standard | Document types | Current INVOXA stage | Official source |
|---|---|---|---|---|---|
| EN 16931 | EU/EEA | Semantic model with UBL 2.1 and CII D16B bindings | Invoice/CreditNote depending syntax | UBL/CII XSD and Schematron 1.3.17 implemented | [EC artifact registry](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108974/Registry+of+supporting+artefacts+to+implement+EN16931) |
| OASIS UBL 2.1 | EU/EEA and national profiles | UBL syntax | Invoice/CreditNote | Parsing and XSD implemented | [OASIS UBL](https://docs.oasis-open.org/ubl/os-UBL-2.1/UBL-2.1.html) |
| UN/CEFACT CII D16B | EU/EEA | CII D16B syntax | Invoice; credit-note support not comprehensively confirmed | Parsing and D16B XSD/EN 1.3.17 implemented | [UNECE](https://unece.org/trade/uncefact) |
| Peppol BIS Billing 3.0 | Cross-border; many European public/private sectors | UBL 2.1 CIUS | Invoice and CreditNote | Exact identification implemented; validation unsupported | [OpenPeppol](https://docs.peppol.eu/poacc/billing/3.0/) |

## Existing profile implementations

| Profile | Countries | Syntax | Profile ID evidence | INVOXA capability |
|---|---|---|---|---|
| XRechnung 3.0.2 | Germany | UBL Invoice/CreditNote and CII D16B | CustomizationID or Guideline ID | UBL Invoice/CreditNote CIUS and CII D16B Invoice; CII CreditNote, CVD and unsupported combinations remain restricted |
| Peppol BIS 3.1.0 | Cross-border | UBL 2.1 | CustomizationID and ProfileID 01/02 | Identification supported; validation unsupported |
| Factur-X/ZUGFeRD | France/Germany | CII + PDF/A-3 hybrid | Guideline ID and exact attachment filename | Identification and generic CII parsing; no profile XSD/Schematron/PDF/A-3 |
| FatturaPA | Italy | FatturaPA XML | `FPA12`/`FPR12` `versione` | Parsing/PDF; national XSD and SdI validation unsupported |
| ebInterface | Austria | ebInterface XML | 6.1 namespace | Parsing/PDF; national XSD/business rules unsupported |

## National formats requiring future implementation

| Format/profile | Countries | Underlying syntax | Implementation status | Primary blocker |
|---|---|---|---|---|
| KSeF FA(3) | Poland | KSeF XML/schema distinct from UBL/CII | UNSUPPORTED | Exact parser/model and clearance API scope |
| Facturae | Spain | Spanish national XML with XMLDSig/XAdES | IDENTIFICATION ONLY | Namespace identified; current XSD/business/signature package blocked |
| NLCIUS/SI-UBL | Netherlands | UBL 2.1 profile | PARTIALLY_SUPPORTED | SI-UBL 2.0.3.14; CII 1.0.3.14; G-account UBL only |
| KSeF FA(3) | Poland | National XML | IMPLEMENTED WITH LIMITATIONS | Parsing and official 1-0E XSD validation; business rules/code lists/submission unsupported |
| OIOUBL/Danish Peppol CIUS | Denmark | UBL; separate OIOUBL production profile | BLOCKED | OIOUBL 2.1 remains production; official package unreachable, exact commit/license/fixtures unverified |
| EHF | Norway | Peppol BIS/UBL | DOCUMENTED ONLY | EHF is UBL/Peppol-based; exact national package and fixture unverified |
| Finvoice/TEAPPSXML | Finland | Two distinct national XML formats | BLOCKED | Finvoice 3.0 and TEAPPSXML 3.0 documented; exact pinned licensed runtime packages unavailable |
| Svefaktura | Sweden | Legacy XML | LEGACY/DOCUMENTED ONLY | Svefaktura 1.0 is not current; official package/fixtures unverified |
| CIUS-PT | Portugal | UBL 2.1 EN 16931 CIUS | UNSUPPORTED | Official release/artifacts/fixtures unknown |
| ISDOC | Czechia | ISDOC XML | IMPLEMENTED WITH LIMITATIONS | 6.0.2 detection/parser/XSD; Schematron/signature/PDF hybrid limited |
| e-SLOG | Slovenia | e-SLOG EDIFACT-like XML | IMPLEMENTED WITH LIMITATIONS | 2.0 Invoice/CreditNote detection/parser, official August 2020 XSD, business rules and core code lists; no official Schematron or signature verification |
| Croatian eRačun/HR CIUS | Croatia | UBL/CII under platform policy | BLOCKED | Fiscalization 2.0 and exact 2026 UBL/CII/KPD package unpinned |
| RO_CIUS/RO e-Factura | Romania | UBL 2.1 | UNSUPPORTED | Exact machine-readable package |
| UBL-TR/e-Fatura | Turkey | UBL 2.1 variant | UNSUPPORTED | Tax authority package and document scope |
| SEF | Serbia | National platform format | UNSUPPORTED | Exact publication and artifacts |
| FatturaEU | Italy | UBL/CII with Italian SdI constraints | UNSUPPORTED | Machine-readable profile package |

## Capability status interpretation

- **IDENTIFICATION_SUPPORTED**: exact official identifiers can be recognized.
- **PARSING_SUPPORTED**: source XML can be converted into INVOXA's normalized model.
- **SOURCE_PRESERVATION_VERIFIED**: tests confirm source values and unmapped fields.
- **XSD_VALIDATION_SUPPORTED**: an exact pinned XSD stage passes or fails correctly.
- **EN16931_VALIDATION_SUPPORTED**: official EN rules execute for the syntax.
- **NATIONAL_RULE_VALIDATION_SUPPORTED**: national/CIUS rules execute separately.
- **FULLY_TESTED**: official positive/negative fixtures and a documented release exist.

## Consolidated release status

- **Cross-field/monetary consistency:** UBL and CII invoices now execute an
  independent local reconciliation stage. It reports `INVOXA-MON-001` and
  `INVOXA-MON-002` findings but is not EN 16931 or national conformance.

- **UBL 2.1/CII D16B and EN 16931:** parsing and selected pinned XSD/Schematron stages are implemented; generic syntax passing is not national conformance.
- **Peppol BIS Billing:** exact profile detection and normalized parsing are implemented; runtime Peppol validation remains unsupported.
- **XRechnung:** UBL/CII identification and parsing are implemented; available KOSIT/CIUS runtime combinations remain partial or blocked as shown in stage results.
- **Factur-X/ZUGFeRD:** identification, PDF attachment handling, and generic CII parsing are implemented; profile XSD/Schematron and PDF/A-3 conformance are unsupported.
- **FatturaPA:** parsing/PDF is implemented; official runtime XSD and complete SdI business-rule validation are unsupported.
- **KSeF FA(3):** parser and pinned 1-0E XSD validation are implemented; code-list and submission/acceptance behavior remain availability-gated.
- **Facturae:** identification and parser-tested PDF rendering are implemented; XSD, business rules, signatures, and FACe submission are unsupported.
- **e-SLOG and ISDOC:** parser/XSD subsets are implemented with explicit national-stage limitations and without cryptographic conformance claims.
- **NLCIUS/SI-UBL:** UBL/CII and selected official Schematron stages are partial and license/provenance-gated.
- **Other country entries:** a country or profile in the registry is not a conformance claim. Detection-only, parsing-only, partial, and unsupported entries remain explicitly distinguished in API and frontend status.
