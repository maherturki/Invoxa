# European E-Invoicing Coverage Audit

**Evidence date:** 2026-12-12
**Audit scope:** Phase 40 repository updates; existing implementation status is preserved.
**Related reports:** [Existing formats inventory](EXISTING_FORMATS_AND_PROFILES_INVENTORY.md), [Missing coverage and gaps](MISSING_COUNTRY_COVERAGE_AND_GAPS.md), [Implementation roadmap](POST_AUDIT_IMPLEMENTATION_ROADMAP.md), [Official sources](OFFICIAL_EINVOICING_SOURCES.md).

## Executive summary

INVOXA has a meaningful generic XML ingestion base: secure UBL 2.1 and UN/CEFACT CII parsing, normalized invoice models, PDF rendering, XSD stages, EN 16931 Schematron stages, and additional implementations for XRechnung, FatturaPA, ebInterface 6.1, KSeF FA(3), SI-UBL/NLCIUS, and Facturae identification. However, generic syntax support must not be interpreted as national compliance.

The strongest current implementations are:

- KSeF FA(3) 1-0E: XSD validation plus parsing/PDF tests.
- XRechnung 3.0.2 UBL/CII: identification and pinned artifact evidence; runtime CIUS/XSD validation is blocked by unresolved license/commercial-use clearance.
- NLCIUS/SI-UBL 2.0: parser/detection and Schematron execution with positive, warning, g-account and credit-note fixtures.
- FatturaPA: FPA12/FPR12 identification and parser/PDF support; official XSD and SDI rules are not implemented.
- ebInterface 6.1: parsing and PDF support; 6.0 is recognized but not dispatched.
- Generic UBL/CII: parsing/PDF; CII D16B XSD and EN rules are available. OASIS UBL XSD is blocked at runtime pending package-level redistribution and commercial-use clearance. EN 16931 Schematron runs only when a profile identifier or supported profile establishes applicability.
- Factur-X/ZUGFeRD: exact profile/attachment identification and CII parsing only; profile validation, PDF/A-3 and PDF embedding generation are unsupported.
- Peppol BIS 3.0: exact Profile 01/02 identification and generic UBL parsing; UBL XSD is blocked by OASIS clearance and Peppol-specific release validation is blocked by licensing/package provenance.
- Belgium: domestic BE-to-BE VAT-currency and reverse-charge-clause checks are implemented for UBL Invoice/CreditNote; no separate CIUS is claimed.
- Luxembourg: no extra national CIUS is claimed; public-contract status cannot be derived from invoice XML and remains out-of-band.
- Facturae: namespace/root identification only; no parser or validation.

No country row below should be read as a legal-compliance claim. A parser or PDF is independent of regulatory acceptance.

## Repository inspection methodology

Inspected:

- Git branch and working tree.
- Detection: `backend/app/detection/detector.py`.
- Profile registry: `backend/app/profiles/registry.py`.
- Format parsers: `backend/app/formats/{ubl,cii,fatturapa,ksef,ebinterface}.py`.
- Normalized model: `backend/app/normalization/invoice_model.py`.
- Validation engine and manifest: `backend/app/validation/{service,manifest,artifacts}.py` and `artifact_manifest.json`.
- API pipeline: `backend/app/api/routes/conversions.py` and schemas.
- PDF rendering: `backend/app/rendering/pdf_generator.py`.
- Frontend conversion workflow and five locale dictionaries.
- Unit and fixture tests under `backend/tests`.
- Existing European/audit reports and artifact provenance reports.

The audit separates:

1. syntax and namespace recognition;
2. profile/specification identification;
3. normalized parsing;
4. XML XSD validation;
5. generic EN 16931 validation;
6. national/CIUS validation;
7. code-list validation;
8. signatures and PDF/A-3;
9. PDF rendering and tests.

## Country/profile coverage matrix

Status values are the exact values requested.

| Country | Syntax/format | Profile/specification | Version | Invoice | CreditNote | Identification | Parsing | XSD | EN 16931 | National rules | Code lists | PDF rendering | Tests | Overall status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Germany | XRechnung UBL | XRechnung CIUS/Extension | 3.0.2 | Yes | Yes (CIUS) | Yes | Yes | Yes | Yes | Yes for CIUS/extension | Partial via artifacts | Yes | Mixed official/synthetic | FULLY IMPLEMENTED AND TESTED |
| Germany | XRechnung CII | XRechnung CIUS | 3.0.2 | Yes | No | Yes | Yes | Yes | Yes | Invoice only | Partial | Yes | Official/synthetic + explicit CII CN gap | IMPLEMENTED WITH LIMITATIONS |
| Germany | Factur-X/ZUGFeRD CII | Minimum/BASIC WL/BASIC/EN16931/Extended | 1.10/2.6 | Yes | CII root/CN uncertain | Yes | Partial CII | No | No | No | No | Generic PDF only | Identification tests | IDENTIFICATION ONLY |
| Germany | Peppol/UBL | Peppol BIS Billing 3.0 | 3.0/3.1.0 | Yes | Yes with limits | Yes | Yes | UBL XSD yes | Generic stage only | No | No | Yes | Official fixtures/checksums | IMPLEMENTED WITH LIMITATIONS |
| France | Factur-X/ZUGFeRD CII | MINIMUM/BASIC WL/BASIC/EN16931/EXTENDED | 1.10/2.6 | Yes | Profile unclear | Yes | Partial CII | No | No | No | No | Generic PDF only | Identification/tests | IDENTIFICATION ONLY |
| France | UBL 2.1 | Generic/EN 16931/Peppol | 2.1/3.0 | Yes | Yes | Yes | Yes | Yes | Yes generic | No French national stage | No | Yes | Unit/official fixtures | IMPLEMENTED WITH LIMITATIONS |
| France | CII D16B | Generic/EN 16931 | D16B | Yes | Generic parser only | Yes | Yes | Yes | Yes generic | No French stage | No | Yes | Unit/official fixture | IMPLEMENTED WITH LIMITATIONS |
| Italy | FatturaPA XML | FPA12/FPR12 | 1.2 | Yes | Parser does not separate CN semantics | Yes | Yes | No | No | No | No | Yes | Unit/official fixtures | IMPLEMENTED WITH LIMITATIONS |
| Italy | UBL/CII | EN 16931/Peppol where used | 2.1/D16B/Peppol 3 | Yes generic | Yes generic | Yes | Yes | Yes | Yes generic | No FatturaPA national stage | No | Yes | Generic tests | IMPLEMENTED WITH LIMITATIONS |
| Poland | KSeF FA(3) | FA (3) | 1-0E | Yes | Correction variants partially mapped | Yes | Yes | Yes | Not applicable | No KSeF business/transmission rules | Partial/country codes XSD | Yes | Unit/official fixture evidence | IMPLEMENTED WITH LIMITATIONS |
| Poland | Peppol BIS 3.0 | UBL 2.1 | 3.0 | Yes | CreditNote | Yes | Yes | UBL XSD | Generic only | No Polish PEF/KSeF national stage | No | Yes | Checksums and generic tests | IDENTIFICATION ONLY |
| Romania | RO_CIUS UBL | RO_CIUS 1.0.1 | 1.0.1 UNVERIFIED | No | No | No | No | No | No | No | No | Generic UBL if parsed | None | NOT IMPLEMENTED |
| Romania | UBL 2.1 | EN 16931/generic | 2.1 | Yes generic | Yes generic | Yes | Yes | Yes | Yes generic | No RO_CIUS | No | Yes | Generic tests | IMPLEMENTED WITH LIMITATIONS |
| Belgium | Peppol BIS Billing 3.0 | Peppol Billing 3.0 CIUS | 3.0.22 -> 3.1.0 on 2027-02-22 | Yes | Yes | Yes | Yes generic | Generic XSD stage | Generic EN only | Belgian domestic VAT-currency and reverse-charge text checks | Peppol code lists blocked | Yes | 4 synthetic country-rule fixtures | IMPLEMENTED WITH LIMITATIONS |
| Croatia | HR/CIUS/eRačun | Croatian CIUS | UNVERIFIED | No | No | No | No | No | No | No | No | Generic UBL/CII only | None | UNVERIFIED |
| Greece | Peppol BIS/EN16931 | Peppol BIS 3.0 | 3.0 | Yes generic | CreditNote generic | Yes | Yes generic UBL/CII | UBL/CII generic | Generic only | No myDATA/KED payload rules | No | Yes generic | Generic tests | IDENTIFICATION ONLY |
| Latvia | eAddress/Peppol | Peppol BIS 3.0 | 3.0 | Yes generic | Yes generic | Yes | Yes generic UBL | UBL XSD | Generic only | No Latvian national profile stage | No | Yes | Generic tests | IDENTIFICATION ONLY |
| Slovakia | Peppol BIS Billing | Peppol BIS 3.0 | 3.0 | Yes generic | Yes generic | Yes | Yes generic UBL | UBL XSD | Generic only | No 2027-specific profile confirmed | No | Yes | Generic tests | IDENTIFICATION ONLY |
| Spain | Facturae | Facturae national | Current version UNVERIFIED | No | No | Yes | No | No | No | No | No | No | No runtime official test | IDENTIFICATION ONLY |
| Spain | UBL/CII/EN16931 | Generic or public-sector profile | 2.1/D16B | Yes generic | Yes generic | Yes | Yes | Yes | Yes generic | No Crea y Crece/VeriFactu/SII stage | No | Yes | Generic tests | IMPLEMENTED WITH LIMITATIONS |
| Slovenia | e-SLOG 2.0 | e-SLOG national extension | 2.0 UNVERIFIED | No | No | No | No | No | No | No | No | Generic UBL/CII only | None | NOT IMPLEMENTED |
| Bulgaria | EN16931/UBL/CII | Generic core standard | 2.1/D16B | Yes generic | Yes generic | Yes | Yes | Yes | Yes generic | No national CIUS (officially no separate CIUS) | No | Yes | Generic tests | IMPLEMENTED WITH LIMITATIONS |
| Luxembourg | Peppol BIS Billing | Peppol 3.0 CIUS | 3.0.22 -> 3.1.0 on 2027-02-22 | Yes generic | Profile 01 only | Yes | Yes | Generic XSD stage | Generic EN only | No separate national CIUS; public-contract applicability is out-of-band | Peppol code lists blocked | Yes | Synthetic public-procurement-context fixture | IDENTIFICATION ONLY |
| Ireland | Peppol BIS Billing | Peppol 3.0 CIUS | 3.0/3.1.0 | Yes generic | Yes generic | Yes | Yes | UBL XSD | Generic only | No Irish national profile stage | No | Yes | Generic tests | IDENTIFICATION ONLY |

## Overall findings

### Reachable runtime

The API accepts XML and PDF, dispatches detected parsers, validates parsed documents, stores sessions, and renders PDFs. Hybrid-PDF detection only proves that an attachment exists/has XML content; it does not prove PDF/A-3 conformance or Factur-X profile validity.

### Validation boundaries

The CII D16B XSD stage is usable for technical syntax; the OASIS UBL XSD artifacts are blocked pending license clearance. EN 16931 rules run only for documents whose identifiers establish that profile (or another supported profile that requires those rules). NLCIUS rules execute from their pinned, license-cleared stylesheet package. XRechnung is identified but its CIUS/XSD stages are blocked pending KoSIT commercial-use and CEN reproduction evidence. KSeF has XSD only. Peppol, Factur-X/ZUGFeRD, FatturaPA, ebInterface and Facturae lack or explicitly block their national profile stages. FatturaPA and KSeF also do not implement transmission or government acceptance.

### PDF and normalized model

PDF rendering is a source-independent capability once parsing succeeds. Country-specific fields that are unmapped are retained in `UnmappedField` for UBL, CII, FatturaPA, ebInterface and KSeF, in varying completeness. The PDF must not claim legal compliance.

## Key release limitations

- No PDF/A-3 generation or conformance.
- No signatures/SDI/FatturaPA verification.
- No Peppol profile package or license clearance.
- No Factur-X/ZUGFeRD profile validation or PDF/A-3.
- No complete Romanian, Croatian, Greek, Slovenian or Spanish national stages.
- No real-time fiscalization/reporting/transmission implementation.
- No UI legal-compliance claim should be inferred from `valid_with_warnings`.
