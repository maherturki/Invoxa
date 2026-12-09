# INVOXA Format Support

This page describes what the repository implements, not what the named
standards or national platforms support. Detection or parsing must not be
interpreted as standards compliance.

## Implemented in INVOXA

| Input family | Current implementation | Important limitation |
|---|---|---|
| UBL XML | Basic root-based detection and normalized field extraction | No UBL XSD, EN 16931 rules, Peppol rules, or national CIUS validation |
| UN/CEFACT CII XML | Basic root-based detection and normalized field extraction | No CII XSD, EN 16931 rules, or profile-specific validation |
| FatturaPA XML | Basic root-based detection and field extraction | FPR12/FPA12 are not distinguished from the root element; no official XSD or SDI business-rule validation |
| PDF/A-3 with an XML attachment | Attempts to extract an XML attachment, then processes the extracted XML as UBL/CII/FatturaPA | Attachment extraction does not establish PDF/A-3 conformance or prove that the attachment is the authoritative invoice |
| PDF presentation | Renders the normalized model through the backend PDF pipeline | Rendering is not validation and does not create a compliant source invoice |

The syntax parsers and renderer have unit/integration coverage, but the
repository has no official profile conformance fixture suite. The existing
inline UBL test is not a complete EN 16931 or UBL schema test. CII and
FatturaPA are not backed by official profile fixture suites.

Profile names such as Peppol BIS Billing, XRechnung, ZUGFeRD, and Factur-X may
be recognized from XML text, but the detector does not establish a reliable
profile version or validate the profile's rules. The generic UBL/CII adapters
may still be used to extract fields after detection; that is syntax parsing,
not profile-specific implementation.

## Planned validation work

INVOXA currently bundles no official XSD, Schematron, XSLT validation, or
code-list validation packages. This applies to EN 16931, Peppol, XRechnung,
Factur-X/ZUGFeRD, FatturaPA, and every other national format in the European
scope.

See the [European support matrix](FORMAT_PROFILE_SUPPORT_MATRIX.md) for
versioned specification evidence and implementation status, and the
[validation artifact inventory](VALIDATION_ARTIFACT_INVENTORY.md) for official
artifact sources and licensing questions. Those documents are research
references, not a declaration that the formats are implemented.
