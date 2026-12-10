# Factur-X / ZUGFeRD Support

## Verified capabilities

INVOXA can:

- Extract a unique `factur-x.xml` or `ZUGFeRD-invoice.xml` CII attachment
  from a PDF.
- Reject oversized, malformed, duplicate, or ambiguous XML attachments.
- Recognize exact Factur-X profile guideline URNs for MINIMUM, BASIC WL,
  BASIC, EN 16931 and EXTENDED.
- Keep profile identification separate from CII syntax, EN 16931,
  profile-validation and PDF/A-3 statuses.

## Unsupported capabilities

INVOXA does not claim:

- Factur-X 1.09.2 / ZUGFeRD 2.5.2 profile conformance.
- Factur-X 1.10 / ZUGFeRD 2.6 conformance.
- CII D22B or D25A XSD validation.
- Profile-specific Schematron validation.
- PDF/A-3 conformance.
- XML/PDF metadata equivalence.
- CreditNote support.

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
