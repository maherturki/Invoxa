# Missing Country Coverage and Gaps

**Evidence date:** 2026-12-10

The classifications below are technical and regulatory-neutral. They distinguish basic rendering, profile identification, technical validation, national business rules and compliance claims.

## Germany

- **Implemented:** XRechnung 3.0.2 UBL CIUS/Extension and CII CIUS, generic UBL/CII/EN16931, Peppol identification, and Factur-X/ZUGFeRD CII parsing/identification.
- **Missing:** XRechnung CII CVD and CII CreditNote national validation, older 2.x handling, and complete profile/PDF validation for all Factur-X 1.10/ZUGFeRD 2.6 profiles.
- **XSD:** CII D16B and UBL XSD are present for supported paths.
- **PDF/A-3:** not implemented.
- **Tests:** add independent official negative/positive fixtures for CII CreditNote and CVD and positive/negative all six hybrid profiles.
- **Priority:** regulatory-critical for public-sector XRechnung; basic rendering already exists for parsed UBL/CII.
- **Licensing:** Factur-X/ZUGFeRD release is blocked in the manifest for redistribution/license review.

## France

- **Implemented:** generic UBL/CII and EN16931 parsing/PDF plus Factur-X/ZUGFeRD exact CII profile identification.
- **Missing:** Factur-X profile XSD/Schematron and code lists for all profiles, credit-note-specific handling, approved-platform transmission, and French B2B/real-time reporting stages.
- **Basic rendering:** generic CII parser is sufficient for many documents, but profile-specific fields can remain unmapped.
- **Tests:** all profile IDs, Invoice/CreditNote, malformed/unknown IDs, PDF attachment names and namespaced payload variants.
- **Licensing:** official Factur-X 1.10/ZUGFeRD 2.6 artifact package is blocked.
- **Compliance:** no compliant claim is possible until profile, PDF/A-3 and platform requirements are covered.

## Italy

- **Implemented:** FatturaPA FPA12/FPR12 root, namespace and version identification; parser and PDF model.
- **Missing:** official FatturaPA XSD, document-type-specific cross-validation, tax/nature/code-list validation, correction/cancellation semantics, SDI transmission/status and signatures.
- **Document types:** `TD01`-family ordinary, simplified, credit notes and corrections need explicit normalized fields and tests.
- **Mapping:** totals/net/tax values are incomplete in the normalized model; some legal fields remain unmapped.
- **PDF:** parsed ordinary invoices render; credit/correction rendering needs dedicated tests and labels.
- **Validation:** no national XSD or SdI business rules.

## Poland

- **Implemented:** exact KSeF namespace/header detection, FA(3) 1-0E parser, XSD, country codes, PDF, invoice and fixture tests.
- **Missing:** complete correction and all FA(3) variants, full code-list semantics, Schematron/business rules if required, and transmission/authentication/UPO/status polling.
- **Normalized model:** correction references and Polish-specific tax fields are not fully modeled.
- **Rendering:** generic invoice PDF works; correction-specific presentation needs tests.
- **Licensing:** not reported blocked; preserve official KSeF provenance/checksum governance.
- **Compliance:** offline parsing/XSD is not submission or acceptance.

## Romania

- **Implemented:** generic UBL 2.1 and CII D16B/EN16931 can parse/render; generic UBL/CII XSD exists.
- **Missing:** RO_CIUS 1.0.1 exact identifiers, official UBL Schematron, code lists, Invoice/CreditNote fixtures and Romanian ANAF/e-Factura stages.
- **Separate concern:** no national CII profile or CII Schematron should be inferred; confirm applicability officially.
- **Basic rendering:** generic UBL parser is sufficient once document structure is mapped.
- **Compliance:** blocked until authoritative 1.0.1 packages and licenses are pinned.

## Belgium

- **Implemented:** exact Peppol BIS 3.0 identifier detection and generic UBL parser/PDF/XSD.
- **Missing:** Peppol 3.1.0/Belgian release package, national use rules, B2B CreditNote tests and complete code lists.
- **Profile:** generic Peppol identification is not a Belgian compliance claim.
- **Licensing:** Peppol release is currently blocked by missing clear license/NOTICE evidence.

## Croatia

- **Implemented:** generic UBL/CII/EN16931 parsing and rendering.
- **Missing:** Croatian CIUS/eRačun XSD/Schematron, KPD code lists, exact 2026/2027 schema and Fiscalization 2.0 payloads.
- **Blocked/UNVERIFIED:** no exact official artifact or acceptance package established.
- **Rendering:** generic UBL/CII is useful for basic PDFs but country fields and fiscal codes require mapping.
- **Compliance:** transmission, fiscalization and acceptance must remain out of scope unless separately implemented.

## Greece

- **Implemented:** generic UBL/CII and EN16931, plus Peppol-style identifier detection.
- **Missing:** Greek myDATA payload/contract models, classification codes, VAT/tax fields and an authoritative invoice XSD/profile package.
- **Important boundary:** myDATA reporting payloads are not equivalent to Peppol/EN16931 invoice syntax.
- **Tests:** invoice and credit note fixtures, API response mapping and no-auto-compliance claims.

## Latvia

- **Implemented:** generic UBL/CII and Peppol identifier detection.
- **Missing:** Latvian eAddress national data requirements, exact e-invoicing profile, 2028 submission schema and code lists.
- **Jurisdictional profile:** official factsheet currently identifies no additional national CIUS, but exact implementation/eAddress release remains to be confirmed.

## Slovakia

- **Implemented:** generic UBL/Peppol identification and PDF/rendering.
- **Missing:** exact 2027 acceptance profile/package, any separate Slovak CIUS or extension, 2027 code lists and real-time reporting boundary.
- **Official current position:** no separate Slovak CIUS is identified; use generic Peppol BIS 3.0 unless national implementation later changes.
- **Compliance:** future-mandate work should remain blocked pending implementation legislation/artifacts.

## Spain

- **Implemented:** Facturae namespace/root identification only; generic UBL/CII and EN16931 rendering/validation.
- **Missing:** Facturae parser, current XSD 3.2.x, signatures, credit/correction types and code lists.
- **Separate systems:** Crea y Crece B2B, VeriFactu and SII require separate models and must not be conflated.
- **Licensing:** current Facturae package is in the manifest blocked list.

## Slovenia

- **Implemented:** generic UBL/CII/EN16931 paths.
- **Missing:** e-SLOG 2.0 root/profile detection, UBL XSD/Schematron/code lists and exact B2G/2028 B2B release.
- **Rendering:** generic UBL is insufficient to advertise e-SLOG compliance.
- **UNVERIFIED:** official package/effective dates and parser mapping need final confirmation.

## Bulgaria

- **Implemented:** generic UBL/CII/EN16931 parsing and rendering.
- **Missing:** no official Bulgarian CIUS exists; therefore only generic core validation work is justified today.
- **Legislation:** 2028/domestic plans must not be treated as effective.
- **Focus:** shared EN16931 release governance, rather than a national adapter.

## Luxembourg

- **Implemented:** generic UBL/Peppol/CII and EN16931 parsing/rendering.
- **Missing:** Luxembourg-specific public-sector test matrix, Peppol participant/profile release and any national code-list stage.
- **Official position:** no separate national CIUS identified.

## Ireland

- **Implemented:** generic UBL/Peppol/CII and EN16931 parsing/rendering.
- **Missing:** Irish public-sector profile fixture coverage, 2028 B2B domestic implementation package and real-time reporting design.
- **Official position:** Peppol BIS 3.0 is the current public-sector profile; no domestic mandate is currently effective.

## Cross-country missing shared capabilities

- Profile evidence model is insufficient for ambiguous and mixed-syntax profiles.
- Artifact checks for license status are not always enforced for public API selection.
- PDF/A-3 conformance and embedded XML creation are absent.
- Signature presence/verification stages are absent.
- Code-list registries are not a complete shared model.
- Correction/cancellation document semantics differ across FatturaPA, KSeF, CII and UBL.
