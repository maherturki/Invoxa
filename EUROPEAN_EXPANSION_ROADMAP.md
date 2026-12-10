# European Expansion Roadmap

**Evidence date:** 2026-12-10

## Roadmap principle

Prioritize reusable syntax/profile infrastructure and official artifacts before
isolated national parsers.

## Proposed implementation sequence

| Phase | Scope | Dependencies | Acceptance criteria |
|---|---|---|---|
| 18 | EN 16931 regression hardening and deterministic release selection | Existing UBL/CII XSD and 1.3.17 XSLT | Official XSD fixtures, checksum/version selection and independent findings |
| 19 | NLCIUS/SI-UBL | UBL 2.1; exact Dutch package | Official profile fixtures and redistributable rules |
| 20 | Peppol BIS 3.1.0 validation | Official 3.1.0 build/license/XSLT | Positive/negative official fixtures; Invoice and eligible CreditNote support |
| 21 | Factur-X/ZUGFeRD profile validation | CII D22B/D25A packages and PDF/A validator | Official hybrid fixtures, profile rules and PDF/A separation |
| 22 | KSeF FA(3) | Exact Polish XSD and clearance scope | Official fixtures and parser/model verification |
| 23 | FatturaPA 1.2.4 XSD/SdI research | Release XSD/license and technical rules | Exact profile and XSD acceptance boundaries |
| 24 | ebInterface 6.1 XSD | Exact license/NOTICE and XSD commit | Official fixture and XSD validation |
| 25 | Romanian, Croatian, Slovenian and Danish profiles | National official packages | Each package pinned and fully fixture-tested independently |
| 26 | Spain, Czechia and Finland | Facturae/ISDOC/Finvoice exact packages | Official fixture and license evidence |
| 27 | Additional cross-border and Balkan formats | Research gaps closed | Country-by-country artifact and fixture gates |

## Highest-value next targets

1. EN 16931 release determinism.
2. Peppol 3.1.0 UBL Invoice/CreditNote.
3. NLCIUS/SI-UBL because they reuse UBL infrastructure.
4. Factur-X 1.09.2/2.5.2 or the newer 1.10/2.6 release, with PDF/A kept separate.
5. KSeF if official package, fixtures and redistribution are established.

Country count or mandate size alone must not override artifact availability,
licensing, fixture quality and maintenance burden.
