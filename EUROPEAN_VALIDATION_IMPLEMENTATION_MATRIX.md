# European Validation Implementation Matrix

**Evidence date:** 2026-12-13

| Country/profile | Syntax/profile version | Capability state | Implemented stages | Evidence/blocker |
|---|---|---|---|---|
| Cross-border EN 16931 UBL | UBL 2.1 | IMPLEMENTED_PARTIAL | Detection, parsing, EN 16931 1.3.17, cross-field/monetary checks, pinned XSD gate | UBL XSD license gate may be unsupported; overall result remains partial when it is unavailable |
| Cross-border EN 16931 CII | CII D16B | IMPLEMENTED_PARTIAL | Detection, parsing, D16B XSD, EN 16931 1.3.17, cross-field/monetary checks | Official conformance evidence limited |
| Peppol BIS Billing 3.0 | UBL 2.1 | DETECTED_ONLY | Exact profile identification | Peppol XSD/Schematron/code-list package blocked by license/provenance |
| Germany XRechnung | UBL/CII 3.0.2 | IMPLEMENTED_PARTIAL | Detection, parsing, partial bundled XSD/CIUS stages | Unsupported combinations and XSD/CIUS artifact gates remain explicit |
| Germany/France Factur-X and ZUGFeRD | CII D16B/PDF | IMPLEMENTED_PARTIAL | Hybrid attachment extraction, metadata/relationship consistency checks, and generic CII parsing | Official profile XSD/Schematron package is gated; PDF/A-3 result is independent of hybrid profile conformance |
| Italy FatturaPA | FatturaPA 1.2 / XSD 1.2.3 | IMPLEMENTED_PARTIAL | Parsing/PDF, transmission/code-list subset, opt-in locally acquired official XSD 1.2.3 with SHA-256 pinning | Complete SdI business-rule/Schematron validation remains blocked/not implemented; no local XSD is bundled |
| Austria ebInterface | XML 6.1 | IMPLEMENTED_PARTIAL | Detection/parser/PDF | National XSD/business rules unsupported |
| Slovenia e-SLOG | 2.0 August 2020 | IMPLEMENTED_PARTIAL | Verified official XSD, implemented business-rule/code-list subsets, parser/PDF | Aggregate status remains partial; no official Schematron or cryptographic signature verification |
| Czech Republic ISDOC | 6.0.2 | IMPLEMENTED_PARTIAL | Verified official XSD, direct execution of selected official 6.0.2 Schematron rules, positive/negative tests, parser/PDF | Aggregate status remains partial; remaining XSLT2 Schematron source rules are not compiled end-to-end; signature cryptography/ISDOC.PDF remains unsupported |
| Spain Facturae | 3.2.2 | IMPLEMENTED_PARTIAL | Detection, parsing and PDF rendering tested | Current XSD/business/signature packages unavailable or unverified |
| Poland KSeF | FA(3) 1-0E | IMPLEMENTED_PARTIAL | Detection, parser, official 1-0E XSD, local code-list/business-rule subsets | Aggregate status remains partial; complete official business rules, code lists, submission and acceptance unsupported |
| Netherlands NLCIUS/SI-UBL | SI-UBL 2.0.3.14 / NLCIUS-CII 1.0.3.14 | IMPLEMENTED_PARTIAL | Detection, parsing, selected UBL/CII Schematron stages | Other profile/document combinations remain unsupported |
| Romania RO_CIUS | UBL 1.0.1 | DETECTED_ONLY | Exact 1.0.1 identification/parsing | National Schematron/code-list/CII artifacts unpinned |
| Croatia HR CIUS/eRačun | UBL/CII | NOT_IMPLEMENTED | Generic syntax only; national CIUS not identified as supported | Exact 2026 schemas, validator, KPD list and terms must be obtained from [FINA](https://www.fina.hr/digitalizacija-poslovanja/e-racun) or the [EC country factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108879/eInvoicing+in+Croatia) |
| Denmark OIOUBL | OIOUBL 2.1 / Danish Peppol CIUS | BLOCKED_BY_ARTIFACT_OR_LICENSE | No runtime parser/rule package | Official production artifacts, exact release, fixture and redistribution terms required from [NemHandel](https://www.nemhandel.dk/opdateringer-releases/) |
| Portugal CIUS-PT | UBL | BLOCKED_BY_ARTIFACT_OR_LICENSE | No runtime package | Current CIUS release, XSD/Schematron, official fixtures and terms required from [AT](https://www.portaldasfinancas.gov.pt/) / [eSPap](https://www.espap.gov.pt/) |
| Greece | Peppol BIS 3.0 / myDATA | IMPLEMENTED_PARTIAL | Exact profile detection and country-scope check | Peppol rules are license-gated; myDATA is not invoice syntax validation |
| Belgium | Peppol BIS 3.0 (UBL 2.1) | PARTIAL | Exact Peppol identification and selected country-scope checks | No separate cleared Belgian CIUS/rule package; OpenPeppol rules require clearance |
| Luxembourg | Peppol BIS 3.0 (UBL 2.1) | PARTIAL | Exact Peppol identification and selected country-scope checks | No separate cleared Luxembourg CIUS/rule package; OpenPeppol rules require clearance |
| Ireland | Peppol BIS 3.0 (UBL 2.1) | PARTIAL | Exact Peppol identification and selected country-scope checks | No separate cleared Irish CIUS/rule package; OpenPeppol rules require clearance |
| Slovakia | Peppol BIS 3.0 / future national solution (UBL 2.1) | DETECTED_ONLY | Shared syntax/profile identification | Future national release and validator not pinned; Peppol rules require clearance |
| Latvia | EN 16931 / Peppol context (UBL 2.1 / CII D16B) | DETECTED_ONLY | Shared syntax recognition and country-scope warning | No separate national validator or cleared profile package established |
| Bulgaria | EN 16931 / Peppol context (UBL 2.1 / CII D16B) | DETECTED_ONLY | Shared syntax recognition and country-scope warning | No separate national validator or cleared profile package established |
| Estonia | EN 16931 / Peppol context (UBL 2.1 / CII D16B) | DETECTED_ONLY | Shared syntax recognition | No separate current national XML validator/package established |
| Lithuania | EN 16931 / Peppol / SABIS context (UBL 2.1 / CII D16B) | DETECTED_ONLY | Shared syntax recognition | SABIS exchange-specific rules and any national package are not implemented |
| Cyprus | EN 16931 / Peppol context (UBL 2.1 / CII D16B) | DETECTED_ONLY | Shared syntax recognition | No separate national validator or cleared profile package established |
| Hungary | EN 16931 / NAV reporting context (UBL 2.1 / CII D16B) | DETECTED_ONLY | Shared syntax recognition | NAV reporting is distinct; no national invoice-profile validator established |
| Malta | EN 16931 / Peppol context (UBL 2.1 / CII D16B) | DETECTED_ONLY | Shared syntax recognition | No separate national validator or cleared profile package established |
| Sweden | Peppol BIS Billing / legacy Svefaktura (UBL 2.1 / legacy XML) | PARTIAL | Shared Peppol profile identification | Peppol rules require clearance; no current Svefaktura runtime package; legacy format not claimed |
| Finland — Finvoice | Finvoice 3.0 (national XML) | BLOCKED_BY_ARTIFACT_OR_LICENSE | No runtime validator | Exact pinned XSD/package, checksum, license and official fixture required from Finance Finland |
| Finland — TEAPPSXML | TEAPPSXML 3.0 (national XML) | BLOCKED_BY_ARTIFACT_OR_LICENSE | No runtime validator | Exact pinned XSD/package, checksum, license and official fixture required from Tieto |
| Norway — EHF | EHF Post-Award / Peppol BIS (UBL 2.1) | BLOCKED_BY_ARTIFACT_OR_LICENSE | Shared syntax only; no separate EHF runtime stage | Exact current EHF release/profile and cleared national package not established |
| Iceland | EN 16931 / Peppol context (UBL/CII) | NOT_IMPLEMENTED | No country-specific validation stage established | Current national scope/artifacts not researched to a runtime-ready package |
| Liechtenstein | EN 16931 / European exchange context (UBL/CII) | NOT_IMPLEMENTED | No country-specific validation stage established | Current national scope/artifacts not researched to a runtime-ready package |

Capability states use the task definitions; no detection-only or partial item is a conformance claim.

## Release verification

- Backend: `python -m pytest` — 271 passed; the sole warning is a
  Starlette/httpx deprecation notice.
- Backend Ruff: passed.
- Frontend: 24 Vitest tests, ESLint, TypeScript, and production build passed.
- Playwright: the upload, parse, validation-stage display, PDF generation, and
  download workflow passed.
- PDF/A-3B: all 11 generated cases passed veraPDF 1.30.4; each extracted XML
  SHA-256 matched the original source. Detailed machine-readable reports are in
  `backend/tests/artifacts/verapdf/`.
- Full results cover checked-in fixtures and exercised stages only. Profiles
  labeled partial, detection-only, blocked, or unsupported remain so.
