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
- Keep profile identification separate from CII syntax, EN 16931,
  profile-validation and PDF/A-3 statuses.
- Report recognized but unsupported Factur-X/ZUGFeRD profile identifiers
  without dispatching them to the CII invoice parser.

## Unsupported capabilities

INVOXA does not claim:

- Factur-X 1.09.2 / ZUGFeRD 2.5.2 profile conformance.
- Factur-X 1.10 / ZUGFeRD 2.6 conformance.
- CII D22B or D25A XSD validation.
- Profile-specific Schematron validation.
- PDF/A-3 conformance.
- XML/PDF metadata equivalence.
- CreditNote support.

An embedded XML file can be parsed without establishing that its containing PDF
is a conforming PDF/A-3 hybrid. PDF/A-3 requires separate container-level
validation; a missing `/AF` relationship or PDF/A XMP metadata is not inferred
from the XML profile.

The Factur-X 1.09.2/2.5.2 release requires CII D22B artifacts. The newer
1.10/2.6 release requires CII D25A-1 and is not pinned. Neither package is
redistributed here.

## Authoritative references

- Factur-X release page:
  https://fnfe-mpe.org/factur-x/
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
