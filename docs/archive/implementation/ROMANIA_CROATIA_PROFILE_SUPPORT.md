# Romania and Croatia E-Invoice Profile Support

Verification date: 2026-12-12

## Romania

- Official mandate and format: RO e-Factura uses UBL 2.1 XML for B2G, B2B and
  B2C reporting.
- National profile: RO_CIUS 1.0.1.
- Exact UBL customization identifier:
  `urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:1.0.1`
- Supported document roots: `Invoice` and `CreditNote`.
- UBL parser and PDF mapping are available; detection is exact and different
  RO_CIUS versions are not claimed as implemented.
- CII: no authoritative Romanian CII national customization, XSD or
  Schematron package has been pinned. The implementation does not invent a
  Romanian CII profile.
- XSD: blocked. The OASIS UBL 2.1 package is present in the repository for
  generic syntax support, but ANAF's redistributable national XSD package and
  redistribution terms have not been cleared.
- Schematron/business rules: blocked. No license-cleared official ANAF
  RO_CIUS Schematron package is pinned.
- Code lists: blocked. No redistributable Romanian national code-list package
  is pinned.
- Fixtures: synthetic Invoice/CreditNote and unknown-version detection fixtures
  are used. No official ANAF fixture is redistributed.

Official references:

- https://mfinante.gov.ro/ro/web/efactura
- https://www.anaf.ro/
- https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108898/eInvoicing+in+Romania

## Croatia

- Applicable public-procurement syntax: EN 16931 using UBL 2.1 and CII.
- Croatia has a national CIUS/eRačun specification, but no exact Croatian
  customization/guideline identifier, exact CIUS release, official
  redistributable XSD/Schematron package, KPD code-list release or license
  package was established for this implementation phase.
- Supported offline format behavior: generic UBL Invoice/CreditNote parsing
  and PDF rendering remain available. Peppol BIS Billing 3.0 remains a separate
  profile where its exact customization identifier is present.
- Croatian national XSD, CIUS XSLT/Schematron and KPD validation are blocked.
- CII is recorded as an applicable European/country syntax from official
  country-factsheet evidence, but no Croatian CII guideline or national
  Schematron package is claimed.
- Fiscalization 2.0, transmission, authentication, delivery, acceptance and
  status polling are outside scope and are not implemented.
- The repository does not infer a Croatian country profile solely from an
  address country code or an unverified customization identifier.
- Mandatory domestic B2B transition: the official 2025 country-factsheet
  information describes 1 January 2026 implementation for large VAT-registered
  businesses, with the next phase beginning 1 January 2027. This document does
  not convert that transition into an offline profile artifact or claim
  fiscalization acceptance.

Official references:

- https://www.fina.hr/eng/business-digitalization/e-invoice
- https://www.fina.hr/eng/public-services/e-invoice/sending-einvoices-through-peppol-network
- https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108879/eInvoicing+in+Croatia

## License and redistribution posture

National runtime validation is not enabled until the exact official package,
release, checksum, license and fixtures are available. Identification and
generic UBL parsing remain distinct from national validation.
