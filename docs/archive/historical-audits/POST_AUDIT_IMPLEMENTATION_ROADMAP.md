# Post-Audit Implementation Roadmap

**Evidence date:** 2026-12-10

This roadmap adds capabilities in dependency order while preserving all existing implementations. It intentionally separates rendering from validation and regulatory claims.

| Task ID | Country | Format/profile | Missing capability | Dependencies | Priority | Regulatory relevance | Complexity | Acceptance criteria |
|---|---|---|---|---|---|---|---|---|
| SHARED-01 | Cross-border | Detection/model | Ambiguity model for mixed UBL/CII profiles and unknown versions | Existing detector tests | P0 | Reliable identification | Medium | Unknown/unsupported profiles retain syntax, confidence and reasons; no false compliance |
| SHARED-02 | Cross-border | XSD/Schematron | License-aware artifact selection and manifest enforcement | Artifact manifest | P0 | Regulatory claim | Medium | Blocked releases cannot be reported as validation; runtime reports blocked reason |
| SHARED-03 | Cross-border | Normalized model | Correction, cancellation and credit-note semantics | Existing parsers | P0 | Technical rendering | High | Explicit document-type field and correction references for UBL/CII/KSeF/FatturaPA |
| SHARED-04 | Cross-border | PDF | PDF/A-3 conformance and embedded XML generation | PDF/rendering engine | P1 | Hybrid compliance | High | Conformance tests, embedded XML tests and no legal-compliance claim |
| SHARED-05 | Cross-border | Tests | Shared official-fixture provenance runner | Fixture directories | P0 | Reliability | Medium | Official vs synthetic fixtures labeled; checksums and provenance enforced |
| DE-01 | Germany | XRechnung CII | CII CreditNote and CVD exact profiles | SHARED-01/02 | P1 | Public-sector | Medium | Positive/negative official fixtures and separate status from CIUS |
| DE-02 | Germany/France | Factur-X/ZUGFeRD | All profiles and PDF/A-3 stage | SHARED-04; licensed artifacts | P1 | French/German hybrid | High | All profiles identified and XSD/profile rules run if licensed; PDF/A-3 separate |
| FR-01 | France | Factur-X 1.10 | Profile mapping and French national stage | DE-02 | P1 | 2026/2027 mandate | High | Invoice/CreditNote/profile matrix, official fixture and no transmission claim |
| IT-01 | Italy | FatturaPA | XSD, correction types and code lists | SHARED-02/03 | P1 | Mandatory B2B | High | TD-type/correction tests and official XSD pass/fail suite |
| IT-02 | Italy | FatturaPA | SdI signatures/transmission/status | IT-01; external platform decision | P2 | Regulatory acceptance | High | Clearly separated optional integration; offline validation never implies acceptance |
| PL-01 | Poland | KSeF FA(3) | Correction variants and complete code lists | SHARED-03; official KSeF packages | P0 | Mandatory KSeF | High | Invoice/correction/offline fixtures and complete XSD/code-list behavior |
| PL-02 | Poland | KSeF | Authentication/submission/UPO/status | Separate service integration | P3 | Optional transmission | High | Implemented only as a separate integration; never in PDF rendering |
| RO-01 | Romania | RO_CIUS 1.0.1 | Official UBL profile package | SHARED-02 | P1 | Mandatory domestic | High | Exact identifiers, XSD/Schematron, code lists and Invoice/CreditNote tests |
| BE-01 | Belgium | Peppol BIS 3.0 | Phase 40 implemented: verified domestic requirements and no-separate-CIUS evidence; shared Peppol rule/code-list stages remain blocked pending clearance | Shared adapter and official source review | P0 | 2026 B2B mandate | High | Exact profile IDs, release selector, Invoice/CreditNote country tests; no complete Peppol conformance claim |
| HR-01 | Croatia | Croatian CIUS/eRačun | Exact schemas and KPD code lists | Official package/licensing | P1 | 2026/2027 B2B | High | CIUS identification, XSD/profile, Invoice/CreditNote, KPD tests |
| HR-02 | Croatia | Fiscalization 2.0 | Fiscalization/reporting integration | HR-01; authority API | P3 | Government acceptance | High | Separate integration status and no offline rendering compliance claim |
| GR-01 | Greece | Greek e-invoice/Peppol | Official invoice representations | SHARED-01/02 | P1 | 2026 B2B mandate | Medium | Parse/render only confirmed official payload types |
| GR-02 | Greece | myDATA | Reporting API adapter | Separate schema/API research | P3 | VAT reporting | High | Explicit reporting-only status; no invoice-format equivalence |
| LV-01 | Latvia | Peppol/eAddress | 2028 data requirements | Official VID package | P2 | 2028 mandate | Medium | Effectively confirmed schema and fields or remains UNVERIFIED |
| SK-01 | Slovakia | Peppol 3.0 | 2027 national implementation package | Official Slovak/ViDA release | P2 | 2027 mandate | Medium | No separate Slovak profile unless authority confirms one |
| ES-01 | Spain | Facturae | Current parser and XSD | SHARED-03; official license-clear package | P1 | Public-sector/Facturae | High | 3.2.x official positive/negative, Invoice/credit/correction, signature stages |
| ES-02 | Spain | Crea y Crece | Separate B2B platform/model | ES-01; national authority model | P2 | Domestic B2B | High | No VeriFactu/SII/Facturae conflation |
| ES-03 | Spain | VeriFactu/SII | Separate reporting integrations | Authority APIs | P3 | Reporting | High | Separate reporting-only APIs and explicit status |
| SI-01 | Slovenia | e-SLOG 2.0 | UBL XSD/profile and code lists | SHARED-02; official PPA package | P2 | 2028 mandate | Medium | Exact 2.0 package, Invoice/CreditNote fixtures |
| BG-01 | Bulgaria | EN16931 generic | Confirm no national CIUS and shared validation | Shared EN16931 suite | P3 | Public-sector | Low | Negative result in official source document and no fake national profile |
| LU-01 | Luxembourg | Peppol B2G | Phase 40 implemented: no national CIUS established; public-contract status cannot be derived from invoice XML | Shared adapter and official source review | P1 | Public-sector | Medium | Context fixture and explicit non-inference; no full Peppol conformance claim |
| IE-01 | Ireland | Peppol/public sector | Irish public-sector fixture matrix | Peppol package | P2 | Public-sector/2028 plan | Medium | Profile and document-type coverage plus future mandate evidence |
| CROSS-01 | Cross-country | Regression suite | Cross-country parser/detector regression | SHARED-01/05 | P0 | Preservation | Medium | Existing Austria/Netherlands/Italy/Poland/NLCIUS/XRechnung suites remain green |
