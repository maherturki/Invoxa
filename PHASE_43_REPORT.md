# Phase 43 — Slovenia e-SLOG and Verified Greek Invoice Formats

## Verified profiles

### Slovenia: e-SLOG 2.0

- **Release:** e-SLOG 2.0 Electronic Invoice, August 2020 English package.
- **Syntax/profile:** XML-based UN/EDIFACT INVOIC D.01B representation,
  namespace `urn:eslog:2.00`, root `Invoice`.
- **Document types:** Invoice (`D_1001=380`) and CreditNote
  (`D_1001=381`). The root remains `Invoice`; e-SLOG does not use a separate
  `CreditNote` XML root.
- **Structure:** `M_INVOIC` contains the UNH/BGM/DTM segments and SG2, SG7,
  SG26, SG50 groups used for parties, currency, lines and totals.
- **EN 16931 mapping:** the official documentation explicitly maps e-SLOG
  business terms to EN 16931 and defines Slovenian national extensions.
- **XSD:** `eSLOG20_INVOIC_v200.xsd` with `xmldsig-core-schema.xsd`.
- **Schematron:** no official e-SLOG Schematron is published in the August
  2020 package. INVOXA therefore implements separate semantic business checks
  instead of claiming Schematron validation.
- **Code lists:** the official schema uses UN/EDIFACT code elements; core
  document-type and VAT-category code checks are implemented separately.
- **B2G/B2B:** the official EPOS material states that e-SLOG 2.0 is the most
  widely used Slovenian standard and is formally prescribed for invoices sent
  to budget users. It is also implemented for general B2B electronic
  invoicing; no separate B2B-only syntax is introduced.
- **License/redistribution:** GZS publishes the materials for free electronic
  commerce use and prohibits editing the schemas. The unchanged XSD and XML
  Signature dependency are bundled with the published terms recorded in the
  artifact manifest. The terms do not constitute an SPDX-style license and do
  not grant a separate formal license for modified schemas.

Official sources:

- <https://www.epos.si/eslog>
- <https://epos.si/assets/docs/e-SLOG-2.0-08-2020-EN.zip>
- <https://www.gov.si/zbirke/storitve/posiljanje-eracunov/>

### Greece: confirmed invoice exchange profile

- **Profile:** Peppol BIS Billing 3.0, a CIUS of EN 16931.
- **Customization identifier:**
  `urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0`.
- **Process identifiers:** `urn:fdc:peppol.eu:2017:poacc:billing:01:1.0`
  and `urn:peppol:bis:billing_with_response`.
- **Syntax:** OASIS UBL 2.1, `Invoice` and `CreditNote`.
- **Release:** Peppol BIS Billing 3.0; the current published release documentation
  is 3.0.22-hotfix.
- **XSD/Schematron:** the official Peppol documentation publishes UBL
  Invoice/CreditNote syntax and EN 16931/Peppol Schematron downloads. INVOXA
  does not bundle them because their redistribution/license clearance is not
  established in the existing validation artifact governance.
- **Code lists:** official Peppol code lists include ISO 6523 ICD, EAS,
  ISO 3166-1, ISO 4217, UN/ECE recommendation 20/21, VAT category, document
  type, payment means, allowance/charge, MIME and VATEX lists.
- **National requirements:** no separately established Greek CIUS or
  proprietary invoice syntax is evidenced. Greek invoice exchange uses
  Peppol BIS Billing 3.0 / EN 16931.
- **myDATA boundary:** myDATA is AADE tax-reporting/API data, including
  invoice classification and tax-reporting fields. It is not an invoice
  exchange format and is not parsed or rendered as one. A separate reporting
  integration must map those fields explicitly.
- **Official fixtures:** the repository retains the official OpenPeppol
  3.1.0 example set, but there is no Greek-specific official invoice fixture.
  Those examples are used for generic Peppol parsing and regression only.

Official sources:

- <https://docs.peppol.eu/poacc/billing/3.0/>
- <https://docs.peppol.eu/poacc/billing/3.0/bis/>
- <https://docs.peppol.eu/poacc/billing/3.0/release-notes/>
- <https://docs.peppol.eu/poacc/billing/3.0/compliance/>
- <https://www.aade.gr/en/mydata>

## Implemented validation stages

| Profile | Syntax | XSD | Profile/business rules | Code lists | Signature |
|---|---|---|---|---|---|
| e-SLOG 2.0 | Separate detection | Official August 2020 XSD | Implemented semantic checks | Core document/VAT category checks | Not implemented |
| Peppol BIS Billing 3.0 | Generic UBL detection | Existing generic stage only | Existing Peppol stage remains unsupported | Existing Peppol stage remains unsupported | Not applicable |
| Greece national boundary | Separate country check | Not independently inferred from generic UBL | Passes only for exact Peppol identifiers with a Greek party | Inherits the separate Peppol stage | Not applicable |

Generic Peppol or EN 16931 success does not automatically produce Greek
national validation. The country-specific stage is separately reported and
passes only when the exact Greek Peppol profile is identified.

## Fixtures and tests

- Official unchanged e-SLOG 2.0 August 2020 invoice fixture:
  `official/eslog/e-SLOG-2.0-August-2020-invoice.xml`.
- Official e-SLOG Invoice and derived CreditNote positive coverage.
- Negative XSD, business-rule and code-list mutations.
- Parser mapping, unknown-field preservation and PDF rendering coverage.
- Greek Peppol country-stage coverage using the official Peppol example set
  with Greek party countries.
- Generic UBL/CII, Peppol, and existing country regressions remain in the
  repository test suite.

## Blocked items

- No official e-SLOG Schematron is available; the implemented business rules
  are not represented as a Schematron artifact.
- e-SLOG cryptographic signature verification is not implemented.
- Peppol 3.0 XSD/Schematron/code-list runtime validation remains blocked by
  the existing artifact-license governance.
- No Greek-specific invoice fixture, Greek CIUS or proprietary Greek invoice
  syntax is claimed.
- myDATA reporting integration is intentionally outside invoice parsing,
  rendering and validation.
