# Factur-X / ZUGFeRD Support

## Verified capabilities

INVOXA can:

- Inspect embedded files in the PDF name tree and document-level `/AF`
  associated-file array, de-duplicating references to the same file.
- Extract a unique, well-formed CII attachment named `factur-x.xml` or
  `ZUGFeRD-invoice.xml` (case-insensitive), or a noncanonical XML attachment
  whose exact guideline URN identifies a supported Factur-X profile. A
  document-level `/AF` file with `/AFRelationship /Alternative` and the
  EN 16931 guideline identifier is also recognized.
- Use a supported Factur-X profile URN, CII root and namespace as evidence for
  a noncanonical filename; arbitrary XML attachments are not treated as
  invoices. XML MIME types are also inspected when the filename has no `.xml`
  suffix.
- Reject oversized, malformed, duplicate, or ambiguous XML attachments.
- Recognize exact Factur-X profile guideline URNs for MINIMUM, BASIC WL,
  BASIC, EN 16931 and EXTENDED.
- Report the profile family and preserve the original guideline identifier.
- Keep profile identification separate from the CII document release,
  profile-validation and PDF/A-3 statuses.
- Report recognized but unsupported Factur-X/ZUGFeRD profile identifiers
  without dispatching them to the CII invoice parser.
- Parse identified profile documents through the generic CII adapter only;
  this does not assert Factur-X/ZUGFeRD profile conformance.

## Unsupported capabilities

INVOXA does not claim:

- That the document release can be inferred from its profile URN.
- Factur-X 1.10 / ZUGFeRD 2.6 profile conformance.
- CII D22B or D25A-1 profile-specific XSD validation.
- Profile-specific Schematron validation.
- PDF/A-3 conformance.
- XML/PDF metadata equivalence.
- Profile-specific required-field validation for any profile or document type.

The generic CII adapter preserves Invoice (TypeCode 380) and CreditNote
(TypeCode 381) semantics. This is parsing behavior only; release-specific
profile validation remains blocked.

An embedded XML file can be parsed without establishing that its containing PDF
is a conforming PDF/A-3 hybrid. PDF/A-3 requires separate container-level
validation; a missing `/AF` relationship or PDF/A XMP metadata is not inferred
from the XML profile.

The current official Factur-X 1.10 / ZUGFeRD 2.6 release was published
2026-12-08, takes effect 2027-01-04, and uses CII D25A-1. Its public release
page describes profile-specific validation artifacts, but the gated package
terms do not establish redistribution permission. The package is not
registered or enabled. The exact profile field rules are therefore not
implemented or inferred from the public profile labels.

Detection reports `version: null` for known profile URNs and records the
profile family separately. The stable profile URN is not a release/version
marker. PDF handling reports PDF received, embedded file/XML found, XML
extracted, profile identified, XML parsed, profile validation and PDF/A-3
status separately. PDF/A-3 is `UNSUPPORTED` because no container validator is
run.

## Authoritative references

- Factur-X release page:
  https://fnfe-mpe.org/factur-x/
- FeRD ZUGFeRD release page:
  https://www.ferd-net.de/
- Akretion reference implementation tag `7.10`, commit
  `d0c39409ec2d058ef461d1107791c5dce0f2e513`. Its BSD license covers the
  software implementation, not the redistributive status of third-party official
  Factur-X artifacts included in any downstream package.

## Exact identifiers

- Minimum: `urn:factur-x.eu:1p0:minimum`
- BASIC WL: `urn:factur-x.eu:1p0:basicwl`
- BASIC:
  `urn:cen.eu:en16931:2017#compliant#urn:factur-x.eu:1p0:basic`
- EN 16931: `urn:cen.eu:en16931:2017`
- EXTENDED:
  `urn:cen.eu:en16931:2017#conformant#urn:factur-x.eu:1p0:extended`

ZUGFeRD 2.x identifier family:

- MINIMUM: `urn:zugferd.de:2p0:minimum`
- BASIC WL: `urn:zugferd.de:2p0:basicwl`
- BASIC:
  `urn:cen.eu:en16931:2017#compliant#urn:zugferd.de:2p0:basic`
- EN 16931:
  `urn:cen.eu:en16931:2017#compliant#urn:zugferd.de:2p0:en16931`
- EXTENDED:
  `urn:cen.eu:en16931:2017#conformant#urn:zugferd.de:2p0:extended`

The shared EN 16931 identifier `urn:cen.eu:en16931:2017` is interpreted as
Factur-X/ZUGFeRD only in qualifying hybrid-PDF attachment context; standalone
CII with that ID is not assigned a national jurisdiction or Factur-X release.
