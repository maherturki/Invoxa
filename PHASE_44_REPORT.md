# Phase 44 — Latvia, Slovakia, Ireland and Bulgaria Coverage

Verification date: 2026-12-12

## Shared technical baseline

- Syntax: OASIS UBL 2.1 for Invoice and CreditNote; UN/CEFACT CII D16B.
- EN 16931: validation release `1.3.17`, effective 2026-11-15.
- UBL EN 16931 artifact: `en16931-ubl-1.3.17`.
- CII EN 16931 artifact: `en16931-cii-1.3.17`.
- Peppol BIS Billing: customization
  `urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0`.
- Profile 01: `urn:fdc:peppol.eu:2017:poacc:billing:01:1.0`.
- Profile 02 is accepted only for Invoice:
  `urn:peppol:bis:billing_with_response`.
- Peppol fixture release used for exact profile regression:
  `3.1.0`, published 2026-12-02, effective 2027-02-22.
- Runtime Peppol validation remains unsupported and provenance is license-blocked.
  No claim of Peppol compliance is made from parsing or profile identification.

## Latvia

**Verified legal position**

- Public entities and public-sector counterparties: structured e-invoices have been
  mandatory since 2025-01-01.
- Submission data reporting from the relevant public-sector scope: 2026-01-01.
- Mandatory B2B structured e-invoices: announced for 2028-01-01; not current as of
  2026-12-12.
- Latvian State Revenue Service guidance requires XML conforming to the Latvian
  national standard and Peppol BIS Billing 3.0.

**Formats and profiles**

- UBL / Peppol BIS Billing 3.0.
- EN 16931 as the European semantic and conformance base.
- Invoice and CreditNote use the shared UBL/CII parsers.
- No separate Latvian CIUS or extra Latvian profile identifier is established in
  the implementation.

**Implemented behavior**

- Shared UBL and CII parsing/detection.
- Party-country inference for LV.
- Country-specific scope explicitly states that only shared standards are
  confirmed; no fabricated Latvian national validation is executed.

**Fixture/evidence**

- Official SRS page: https://www.vid.gov.lv/lv/e-rekini
- National standard catalog: https://www.lvs.lv/lv/products/135850
- Peppol specification: https://docs.peppol.eu/poacc/billing/3.0/
- No separate national official XML fixture package or redistributable
  Latvian CIUS/Schematron package was pinned.

## Slovakia

**Verified position**

- Slovakia has an announced domestic e-invoicing implementation with a 2027
  target. The 2027 target is not treated as an effective requirement in this
  runtime.
- No exact mandatory Slovak national syntax, profile identifier, XSD/Schematron
  package or official fixture was confirmed as released and license-cleared.

**Formats and profiles**

- Generic EN 16931 and Peppol BIS Billing 3.0 reuse are represented.
- No speculative Slovak CIUS or parser is implemented.
- Invoice and CreditNote use the shared UBL/CII implementation.

**Implemented behavior**

- Party-country inference for SK.
- Explicit country scope records the 2027 plan and marks national release
  artifacts unimplemented.

**Unverified**

- 2027 invoice XML syntax and exact customization/profile identifiers.
- 2027 code lists and national rules.
- Official fixture package and redistribution license.

## Ireland

**Verified position**

- Public-sector e-invoicing requirements are confirmed for Peppol BIS Billing
  3.0 and EN 16931.
- Future domestic B2B implementation arrangements are not treated as effective
  requirements.

**Formats and profiles**

- Peppol BIS Billing 3.0.
- Profile 01: `urn:fdc:peppol.eu:2017:poacc:billing:01:1.0`.
- Profile 02 Invoice variant:
  `urn:peppol:bis:billing_with_response`.
- Invoice and CreditNote handling follows the shared implementation.

**Implemented behavior**

- Exact Irish party/profile detection reuses the shared Peppol implementation.
- Country-specific status is `PASSED` only for exact Peppol identifiers, while
  profile-rule validation remains explicitly unsupported.
- No claim is made for an effective Irish domestic B2B mandate or national CIUS.

**Evidence**

- European Commission eInvoicing factsheets:
  https://ec.europa.eu/digital-building-blocks/sites/display/DIGITAL/eInvoicing
- Irish public procurement e-invoicing:
  https://ogp.gov.ie/einvoicing/
- Peppol specification: https://docs.peppol.eu/poacc/billing/3.0/
- No Irish national fixture or separate CIUS rule was pinned or invented.

## Bulgaria

**Verified position**

- No separate Bulgarian national CIUS or additional mandatory domestic B2B
  profile is implemented.
- Bulgaria reuses generic UBL/CII, EN 16931 and applicable Peppol capabilities.
- No Bulgarian national validation claim is made beyond shared standards.

**Formats and profiles**

- UBL 2.1 and UN/CEFACT CII D16B.
- EN 16931 UBL/CII.
- Peppol BIS Billing 3.0 when exact identifiers are present.
- Invoice and CreditNote are explicit in shared handling.

**Implemented behavior**

- Party-country inference for BG.
- Country-specific stage is `NOT_APPLICABLE` and scope records the absence of
  extra Bulgarian rules.

**Unverified**

- A redistributable Bulgarian CIUS package or official national fixture:
  none was established.
- Bulgarian-specific code-list or Schematron additions: none were established.

## Tests

- Exact Peppol Invoice and CreditNote party-country resolution for LV, SK, IE,
  and BG.
- Ambiguous/unsupported profile identifiers remain unresolved.
- EN 16931 UBL and CII party-country reuse for all four countries.
- Latvian, Slovak and Bulgarian absence-of-national-CIUS scopes.
- Irish exact public-sector Peppol scope.
- Existing Peppol official fixture checksum and Invoice/CreditNote regressions
  remain in the validation suite.

## Artifact governance

- UBL and CII syntax artifacts are pinned in `artifact_manifest.json`.
- Peppol 3.0.22 and 3.1.0 artifacts are license-blocked and not executed.
- EN 16931 1.3.17 XSLT is pinned and licensed under EUPL-1.2.
- No country-specific XSD/Schematron/code-list package was invented or
  redistributed for LV, SK, IE or BG.
