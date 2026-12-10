# Phase 8 Validation Artifact Plan

This document records the artifact research and implementation boundary for
Phase 8. It is an implementation plan, not a claim that all European invoices
can be validated.

## Selected scope

INVOXA will implement generic EN 16931 processing for:

- UBL 2.1 Invoice and CreditNote syntax.
- UN/CEFACT CII syntax and the EN 16931 CII 1.3.17 rules.

The first implementation will not claim Peppol BIS Billing, XRechnung,
Factur-X/ZUGFeRD or national-CIUS validation.

## Selected official artifacts

| Artifact | Version | Organization | Source | License | INVOXA decision |
|---|---|---|---|---|---|
| UBL 2.1 complete standard package | 2.1, dated 2013-11-04 | OASIS | https://docs.oasis-open.org/ubl/os-UBL-2.1/UBL-2.1.html | OASIS Standard IPR terms; package notices must remain with bundled XSDs | Bundle the Invoice-2.1 and CreditNote-2.1 XSD dependency trees under controlled local resolution |
| EN 16931 UBL validation package | 1.3.17 | European Commission / ConnectingEurope | https://github.com/ConnectingEurope/eInvoicing-EN16931/releases/tag/validation-1.3.17 | EUPL 1.2 | Bundle the precompiled XSLT 2.0 artifact and source attribution |
| EN 16931 CII validation package | 1.3.17 | European Commission / ConnectingEurope | https://github.com/ConnectingEurope/eInvoicing-EN16931/releases/tag/validation-1.3.17 | EUPL 1.2 | Bundle the precompiled XSLT 2.0 artifact for generic CII Schematron/business rules |
| EN 16931 code-list bindings | 1.3.17 package bindings; code-list release 18.0 | European Commission | Official EN artifact repository and 1.3.17 release | EUPL 1.2 for the artifact package; exact external code-list data notices remain subject to release inspection | Execute code-list checks through the packaged official XSLT; do not maintain handwritten duplicate profiles |

## Pinned downloads and checksums

Direct package checksums recorded during the live audit:

- `en16931-ubl-1.3.17.zip`
  SHA-256: `BF02A0E3F6CBE692A4A28E70BE7BDCADED5612B4169B543E13D6CB4F33C29E92`
- `en16931-cii-1.3.17.zip`
  SHA-256: `E5F3235824B6B38454B1D54CF3F14E01EFB5B33971FBEFC4E64997D0EF619E89`
- OASIS `UBL-2.1.zip`
  SHA-256: `60B80D76394A8A2ADD90723ECB8E0E2E9D826775DE9749DF37A72D60703F86ED`

Checksums must be verified by a future artifact-update script or maintainer
review. Runtime invoice processing must not download artifacts.

## XSD and Schematron execution

- XML syntax: `lxml` secure parser with entities disabled, DTD loading disabled
  and network resolution disabled.
- UBL XSD: `lxml.XMLSchema` using the pinned OASIS 2.1 XSD dependency tree.
- CII XSD: **NOT AVAILABLE** in this phase. An official CII D16B XSD download
  could not be verified as the matching artifact set during this audit.
  Therefore CII XSD status is `UNSUPPORTED`, not `PASSED`.
- Schematron/business rules: run the official precompiled XSLT 2.0 artifacts
  with SaxonCHE 13.1.1. The package itself includes the codelist bindings.
- Code-list stage: reported separately only where the official XSLT exposes
  identifiable code-list findings. It is not a separate handwritten engine.
- Peppol and national profiles: `UNSUPPORTED`.

## Execution flow

1. Secure XML well-formedness parse.
2. Detect syntax and profile separately.
3. Run syntax-stage XSD only for UBL 2.1. CII XSD reports unsupported.
4. Run pinned EN 16931 precompiled XSLT for UBL/CII.
5. Parse SVRL `failed-assert` and `successful-report` records.
6. Preserve rule ID, severity, message and generated location.
7. Return version/provenance metadata and stage statuses.

## Deferred artifacts

Peppol 3.0.22-hotfix and Peppol 3.0.21 artefacts are not bundled until package
license, exact archive checksum and compatible EN package composition are
verified. XRechnung, Factur-X/ZUGFeRD and FatturaPA validation artefacts remain
out of scope.
