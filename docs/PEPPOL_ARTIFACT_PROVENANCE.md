# Peppol Artifact Provenance and License Decision

## Release sources

Current selected release:

- Repository: `OpenPEPPOL/peppol-bis-invoice-3`
- Tag: `3.0.22` (2026 October hotfix release)
- Published: 2026-11-04
- Commit: `38d693d71d28d813781323a6ca97324edcc4d239`
- Source: https://github.com/OpenPEPPOL/peppol-bis-invoice-3/releases/tag/3.0.22

Future mandatory release:

- Tag: `3.1.0` (2026 November release)
- Published: 2026-12-02
- Mandatory from: 2027-02-22
- Commit: `35f81dfd97a01043af84e4c546686fd6ff824877`
- Source: https://github.com/OpenPEPPOL/peppol-bis-invoice-3/releases/tag/3.1.0

The runtime selector chooses 3.0.22 from its publication date until
2027-02-21, and 3.1.0 from its mandatory date. OpenPeppol states no separate
mandatory date for 3.0.22, so selection does not imply it is independently
mandatory. The common customization identifier is versioned as BIS Billing
3.0; release selection is separate.

## Official samples

The three samples under `backend/tests/fixtures/official/peppol` are
checksum-pinned copies from the 3.1.0 tag: Profile 01 Invoice, Profile 02
Invoice, and Profile 01 CreditNote. They demonstrate sample identification
only; they are not current-release conformance evidence and do not enable
rule execution. Belgian domestic and Luxembourg fixtures are synthetic and
are registered separately in the fixture manifest.

## Licensing decision

The BIS documentation's copyright statement says the specification may not be
modified, redistributed, sold, or repackaged without prior consent from
OpenPeppol AISBL. The source repository has no clear root LICENSE/NOTICE
establishing redistribution permission for the validation-rule build package.
Artifact-level redistribution and commercial-use permission therefore remain
uncleared. No official Peppol Schematron, compiled XSLT, or Peppol-specific
code-list package is bundled or executed.

Sources:

- [BIS Billing documentation and copyright statement](https://docs.peppol.eu/poacc/billing/3.0/bis/)
- [Official release notes](https://docs.peppol.eu/poacc/billing/3.0/release-notes/)
- [Validation artifacts and code lists page](https://docs.peppol.eu/poacc/billing/3.0/)
