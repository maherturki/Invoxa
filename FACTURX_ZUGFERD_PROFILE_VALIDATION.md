# Factur-X / ZUGFeRD Profile Validation

Profile identification remains available for the exact MINIMUM, BASIC WL,
BASIC, EN 16931 and EXTENDED guideline identifiers in the Factur-X and
ZUGFeRD families. Identification preserves the source URN and reports the
family; it does not prove which published release was used.

- Factur-X: `1.10.0`
- ZUGFeRD: `2.6`
- CII syntax: D25A-1
- Release date: `2026-12-08`
- Effective date: `2027-01-04`
- Official source: FeRD download publication
- Profile-specific package: request-gated; redistribution permission is not
  established by the public release page or Mustang's Apache-2.0 license.
- Runtime profile XSD/Schematron: `UNSUPPORTED` / blocked.
- Generic CII Invoice and CreditNote parsing: available; no profile conformance
  claim.
- Hybrid consistency: an independent stage checks the extracted XML checksum,
  `/AF` relationship and XML MIME type; passing it is not profile conformance.
- Generic PDF/A-3 verification is independent of Factur-X/ZUGFeRD validation.
  VeraPDF reports a result only when configured; a PDF/A pass does not prove
  hybrid profile conformance.

Exact guideline IDs are required. A guideline ID alone does not prove PDF/A-3 conformance or a specific hybrid-PDF package.

Publicly available profile labels do not establish exact field-level
requirements. INVOXA does not infer missing profile rules, required fields, or
document-type eligibility. French domestic B2B obligations, transmission,
platform/PDP integration and reporting remain outside generic Factur-X parsing.

| Profile | Factur-X guideline ID | ZUGFeRD guideline ID | Public profile scope summary | Runtime document handling |
|---|---|---|---|---|
| MINIMUM | `urn:factur-x.eu:1p0:minimum` | `urn:zugferd.de:2p0:minimum` | Minimum header/summary data; the exact required-field list is not verified | Generic CII Invoice (380) and CreditNote (381) parsing; package-level profile eligibility not established |
| BASIC WL | `urn:factur-x.eu:1p0:basicwl` | `urn:zugferd.de:2p0:basicwl` | Header/summary data without line-item detail; exact requirements not verified | Generic CII Invoice (380) and CreditNote (381) parsing; package-level profile eligibility not established |
| BASIC | `urn:cen.eu:en16931:2017#compliant#urn:factur-x.eu:1p0:basic` | `urn:cen.eu:en16931:2017#compliant#urn:zugferd.de:2p0:basic` | Header, summary and line-item data; exact requirements not verified | Generic CII Invoice (380) and CreditNote (381) parsing; package-level profile eligibility not established |
| EN 16931 | `urn:factur-x.eu:1p0:en16931`; hybrid-context alias `urn:cen.eu:en16931:2017` | `urn:cen.eu:en16931:2017#compliant#urn:zugferd.de:2p0:en16931` | EN 16931 semantic model; exact release-specific requirements not verified | Generic CII Invoice (380) and CreditNote (381) parsing; package-level profile eligibility not established |
| EXTENDED | `urn:cen.eu:en16931:2017#conformant#urn:factur-x.eu:1p0:extended` | `urn:cen.eu:en16931:2017#conformant#urn:zugferd.de:2p0:extended` | EN 16931 plus extensions; exact requirements not verified | Generic CII Invoice (380) and CreditNote (381) parsing; package-level profile eligibility not established |

These are identification and generic-parser mappings, not claims that every
profile accepts both document types. The official 1.10/2.6 package advertises
profile-specific XSD/Schematron assets, but its detailed required fields,
document-type matrices and rule content are not established from the public
release notice. Since redistribution terms remain unresolved, none of those
assets are enabled.
