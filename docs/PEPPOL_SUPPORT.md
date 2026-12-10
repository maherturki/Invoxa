# Peppol BIS Billing 3.0 Support

## Selected release

INVOXA's selected release is OpenPeppol BIS Billing 3.0 repository tag
`3.1.0`, commit `35f81dfd97a01043af84e4c546686fd6ff824877`.

- Release name: BIS Version 3.1.0: 2026 November Release
- Publication date: 2026-11-23
- Mandatory from: 2027-02-22
- It updates Peppol BIS Billing 3.0 validation artifacts to CEN 1.3.17.
- Tag `3.1.0` supersedes the October 2026 `3.0.22`/`3.0.22-hotfix` release
  and is the selected latest stable repository release.

## Identification

The exact customization identifier is:

`urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0`

The supported profile identifiers are:

- `urn:fdc:peppol.eu:2017:poacc:billing:01:1.0`
- `urn:peppol:bis:billing_with_response`

Profile 02 is identified for UBL Invoice only. UBL CreditNote uses Profile 01.
CII, ordinary UBL, missing IDs and contradictory IDs are not identified as
Peppol BIS Billing.

## Validation status

Peppol profile-specific Schematron validation remains `UNSUPPORTED`.

The repository has no clear license or NOTICE file. The source build process
uses Docker and VEFA validator tooling, and no official redistributable XSLT
package with verified checksum and license was established. INVOXA therefore
does not bundle or execute Peppol rules.

UBL XSD and generic EN 16931 stages remain independent.

## Fixtures

The repository examples retained under `backend/tests/fixtures/official/peppol`
come from tag `3.1.0`, commit `35f81dfd97a01043af84e4c546686fd6ff824877`:

- `base-example.xml`
- `base-example_profile02.xml`
- `base-creditnote-correction.xml`

They are examples, not conformance guarantees. Their checksums are tested and
their repository licensing remains unverified.
