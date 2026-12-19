# Phase 17 European Coverage Research Report

**Research decision:** RESEARCH COMPLETE WITH GAPS

**Evidence date:** 2026-12-10

## 1. Countries and jurisdictions

The inventory contains:

- 27 EU member states.
- 4 EFTA/EEA jurisdictions: Iceland, Liechtenstein, Norway and Switzerland.
- 20 wider European or geographically European jurisdictions, including the
  United Kingdom, Western Balkan states, Moldova, Ukraine and transcontinental
  states.

## 2. Confirmed national/technical formats

The strongest existing or discovered categories are:

- EN 16931 UBL/CII.
- Peppol BIS Billing.
- XRechnung.
- Factur-X/ZUGFeRD.
- FatturaPA.
- ebInterface.
- KSeF FA(3).
- Facturae.
- NLCIUS/SI-UBL.
- OIOUBL/Danish Peppol CIUS.
- EHF.
- Finvoice/TEAPPSXML.
- Svefaktura.
- CIUS-PT.
- ISDOC.
- e-SLOG.
- Croatian eRačun/HR CIUS.
- RO_CIUS/RO e-Factura.
- UBL-TR and Serbian SEF, both requiring separate confirmation.

## 3. INVOXA current formats

Verified implementation boundaries:

- UBL 2.1 parsing and XSD implemented.
- CII D16B parsing and XSD/EN 16931 implemented.
- XRechnung 3.0.2 partial support implemented.
- Peppol 3.1.0 exact identification implemented; validation unsupported.
- Factur-X/ZUGFeRD identification and generic CII parsing implemented.
- FatturaPA parsing/PDF implemented; national XSD unsupported.
- ebInterface 6.1 parsing/PDF implemented; national XSD unsupported.

Therefore no additional national format should be described as fully supported.

## 4. Additional formats requiring implementation

At least 15 national or cross-border format families require future evidence and
implementation work. The exact count will increase if candidate jurisdictions
publish additional formats.

## 5. Regulatory and artifact gaps

Major regulatory gaps remain in Spain, Croatia, Slovenia, Romania, Serbia,
Bosnia and Herzegovina, Kosovo and other wider-European jurisdictions.

Artifact blockers include:

- Peppol XSLT redistribution/NOTICE clarity.
- Factur-X/ZUGFeRD gated package rights and PDF/A validator availability.
- FatturaPA and ebInterface national XSD redistribution status.
- Missing exact official packages for KSeF, Facturae, NLCIUS, OIOUBL, EHF,
  Finvoice, CIUS-PT, ISDOC, e-SLOG and Croatian/Romanian profiles.

## 6. Language scope

The current implementation supports English, French, German, Italian and Dutch.

The target matrix identifies 34 additional language/locale candidates across
Latin, Greek and Cyrillic scripts. Font and native translation review remain
future work.

## 7. Architecture gaps

The main gaps are:

- Versioned artifact manifest and checksum enforcement.
- Effective-date and invoice-date release selection.
- A unified version/profile registry.
- Separate stage findings instead of only global findings.
- Locale completeness checks.
- Font metadata and regional date/number formatting.

## 8. Recommended implementation order

The proposed roadmap starts with EN 16931 release determinism, then Peppol
3.1.0, NLCIUS/SI-UBL, Factur-X profile validation and KSeF. Subsequent
implementations should be gated by official artifacts, fixture provenance,
license clearance and a passing reference test suite.

## 9. Proposed Phase 18 scope

Phase 18 should not add country formats automatically. A suitable first scope
would be EN 16931 artifact-manifest and deterministic release-selection
hardening, because it reduces risk across all later profiles.

## 10. Final restriction

No parser, validator, API, frontend or runtime artifact was changed. No
deployment or publication was performed.
