# INVOXA Format Support

This page describes the behavior implemented by this repository. Syntax
recognition or field extraction is not standards compliance.

## Parsing and rendering status

| Input family | Detection and parsing | Important limitation |
|---|---|---|
| UBL XML | Recognizes UBL Invoice/CreditNote roots and parses scoped invoice fields, lines, taxes, totals, payments, references, and selected unmapped values. | Generic UBL, EN 16931 and XRechnung 3.0.2 CIUS validation are implemented. Peppol BIS identifiers are detected for supported UBL Invoice/CreditNote profile combinations. Peppol rules and code lists remain unsupported because redistribution-cleared official artifacts were not established. Greece is covered only through the confirmed Peppol BIS Billing 3.0 profile; a separate Greek national CIUS is not claimed. |
| UN/CEFACT CII XML | Recognizes CII roots and parses scoped parties, lines, taxes, totals, payments, references, adjustments, and selected unmapped values, including TypeCode 381 CreditNotes. | Generic D16B XSD and EN 16931 1.3.17 validation are implemented. KoSIT XRechnung 3.0.2 rules include CII Invoice/CreditNote, but XRechnung XSD/CIUS/Extension/CVD stages remain blocked by license clearance; CEN 1.3.16 runs separately. Factur-X/ZUGFeRD profiles are identified and generically parsed only; release-specific D25A-1 validation and PDF/A-3 conformance remain unsupported. |
| KSeF FA(3) XML | Recognizes the exact 2025-06-25 namespace and `FA (3)` / `1-0E` header, parses Polish parties, lines, taxes and totals, and validates the pinned official XSD dependencies. | KSeF business rules, code-list validation, submission, authentication and KSeF acceptance are unsupported. |
| ISDOC 6.0.2 XML | Recognizes the exact Czech ISDOC namespace/root and parses invoice/credit-note parties, lines, taxes and totals. | Official XSD validation is implemented for unsigned and signed structural variants. Schematron execution, cryptographic signature verification and ISDOC.PDF extraction remain unsupported. |
| e-SLOG 2.0 XML | Recognizes the exact `urn:eslog:2.00` namespace/root, supports Invoice and CreditNote document codes 380/381, parses parties, lines, dates, VAT, totals and selected unmapped fields, and validates the official August 2020 XSD. | The official package does not publish a Schematron. Independent business-rule and core code-list checks are implemented. Cryptographic signature verification remains unsupported. The GZS terms permit free electronic-commerce use and prohibit editing the schemas; the artifact is retained unchanged. |
| FatturaPA XML | Parses the FatturaElettronica structure in the v1.2 namespace and identifies FPR12/FPA12 when the `versione` attribute is present. | Parsing and PDF behavior are implemented. Official 1.2.4 XSD and SdI business validation remain unsupported until redistribution and release pinning are established. |
| ebInterface XML | Parses ebInterface **6.1** using its versioned namespace. Older recognized namespaces are reported unsupported. | Parsing and PDF behavior are implemented. Official 6.1 XSD validation remains unsupported because no clear repository license/NOTICE record was established. |
| PDF with an XML attachment | Inspects the embedded-file name tree and document-level `/AF` relationships. Extracts a unique CII attachment using a canonical filename, an exact supported Factur-X profile identifier, or an `/AFRelationship /Alternative` attachment with the EN 16931 identifier; arbitrary XML is not treated as an invoice. | Oversized, malformed, or ambiguous XML is rejected. Extraction does not establish PDF/A-3 conformance, attachment authority, or XML/PDF equivalence. |
| PDF presentation | Renders normalized values through the existing escaped Jinja2 template and Playwright/Chromium pipeline. | PDF rendering is not source validation or PDF/A conformance. |

Phase 7 adds EUPL-licensed official EN 16931 UBL/CII fixtures and public
Italian FatturaPA FPA12/FPR12 examples to the test suite. Their provenance,
redistribution status and patch-level limitations are recorded in
[official fixture provenance](../validation/OFFICIAL_FIXTURE_PROVENANCE.md). The ebInterface
ecosystem sample is publisher-maintained but not bundled because a clear
fixture redistribution license was not established.

`IMPLEMENTED AND TESTED` does not mean standards-conformant. Generic UBL has an
official EN 16931 UBL and CII fixture tests plus real PDF rendering; public
FatturaPA FPA12/FPR12 examples cover parser and PDF behavior. ebInterface 6.1
has a synthetic parser/PDF fixture because the publisher-maintained ecosystem
sample's redistribution terms are not explicitly verified. None has an official
profile-conformance/validation fixture suite. No XSD or Schematron validation
is performed.

The detector reports a profile only when it sees a recognized structured
identifier (for example UBL `CustomizationID` or CII guideline ID). Generic
UBL/CII parsing remains distinct from profile support. Version values are
reported only where the source namespace or identifier supplies evidence; a
profile identifier is not confused with an artifact bundle release.

## API capability fields

`detection.capability_status` describes parser coverage, not legal validity.
`detection.validation_level` remains `NOT_VALIDATED`: the XML is parsed
securely, but no XSD, Schematron, national CIUS, or code-list validation is
performed. `validation_status` is retained for API compatibility and should
not be read as a compliance result. Conversion findings state explicitly that
official validation was not performed.

`detection.validation_capability` is a separate implementation capability
dimension. Generic UBL/CII Schematron validation may report
`SCHEMATRON_VALIDATION_AVAILABLE`. UBL XSD validation may report
`XSD_VALIDATED` in `validation_level`. CII D16B XSD validation is implemented. Peppol CII validation is not
implemented; Peppol is UBL-only for this profile.
Profile validation is not inferred from parsing.

## Deferred support

All other European national formats and profiles remain unsupported, including
but not limited to Finvoice, TEAPPSXML, OIOUBL, EHF,
Svefaktura, e-SLOG, HR CIUS/eRačun, RO_CIUS, and CIUS-PT.
Parsing a shared UBL or CII syntax does not make an unsupported national
profile supported.

INVOXA bundles pinned official UBL 2.1, CII D16B, EN 16931 1.3.17 and
XRechnung 3.0.2 runtime artifacts where redistribution is established. Peppol
3.1.0, Factur-X/ZUGFeRD, FatturaPA national XSD and ebInterface national XSD
remain identification-only or unsupported until redistributable pinned packages
are established. See the [European support matrix](FORMAT_PROFILE_SUPPORT_MATRIX.md)
and [validation artifact inventory](../validation/VALIDATION_ARTIFACT_INVENTORY.md).
