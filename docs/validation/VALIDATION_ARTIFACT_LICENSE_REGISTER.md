# Validation Artifact License Register

The runtime decision is made from the manifest's `license_status`,
`commercial_use_status`, and `redistribution_status` fields. Public availability,
an official URL, or adoption of a standard is not itself redistribution
permission.

## Enabled artifact families

- EN 16931 validation 1.3.17 UBL/CII and CII D16B: manifest records
  EUPL-1.2, a pinned upstream release/revision, local license notice and
  verified checksum. CII validation remains executable. The EN UBL stylesheet
  is executable independently; its UBL XSD stage is separately blocked below.
- KSeF FA(3) 1-0E: pinned repository tag/commit, local MIT notice, verified
  checksums and verified runtime XSD dependencies.
- ISDOC 6.0.2 and Netherlands SI-UBL/NLCIUS 2026-11-27: manifest records
  pinned source revisions, local license notices and verified checksums.
  NLCIUS precompiled stylesheets include the declared CEN rules; their local
  Apache-2.0 notice and exact release checksum are retained.
- XRechnung CEN EN 16931 1.3.16 stylesheets: EUPL-1.2 license evidence and
  pinned checksums are recorded. The XRechnung profile stage still requires
  its separately gated CIUS rules and schemas.

These are artifact-level assessments, not blanket clearance for other
versions, packages, fixtures, or commercial deployment arrangements.

## Runtime blocked

- OASIS UBL 2.1 Invoice/CreditNote XSDs and their shared schema dependencies:
  the package-level OASIS IPR and notices have not been independently cleared
  for redistribution and commercial use. The manifest has no local OASIS
  license notice; the existing standard/package evidence is insufficient to
  clear runtime execution. Their states are `BLOCKED_LICENSE_REVIEW`.
- KoSIT XRechnung 3.0.2 CIUS XSLTs: although Apache-2.0 and CEN reproduction
  terms are recorded, commercial-use clearance remains `REVIEW_REQUIRED`.
  The package's exact CEN permission/notice evidence for the bundled build is
  still incomplete, so the rules are not executed.
- KoSIT XRechnung 3.0.2 UBL/CII XSDs: KoSIT/OASIS/UNECE/CEN package-level
  redistribution and commercial-use evidence is unresolved. The XSDs remain
  blocked even though their files and hashes are present.
- Peppol BIS Billing 3.0.22 (current selection) and 3.1.0 (mandatory from
  2027-02-22): OpenPeppol's BIS copyright statement prohibits modification,
  redistribution, sale, or repackaging without prior consent. No separate,
  redistribution-cleared license/NOTICE for the machine-readable rules
  package was established. Both releases and Peppol code-list validation are
  blocked; no official Peppol rules execute.
- Factur-X/ZUGFeRD 1.10 / ZUGFeRD 2.6: the official release disclaimer and
  terms do not establish redistribution permission for the profile validator
  package; no profile XSD/Schematron is enabled.
- Romania RO_CIUS, e-SLOG, Facturae, FatturaPA and ebInterface remain
  identification/parser-only or unsupported where their exact official
  runtime artifact, provenance, or license evidence is absent.

## Separate deployment review

- SaxonCHE 13.1.1: commercial/deployment terms require review. No commercial
  license key is bundled.
- Playwright 1.65.3: Apache-2.0, subject to retaining notices.
- Chromium: managed browser binary has third-party notices; review the exact
  deployment image if it redistributes Chromium.

No artifact with unresolved license, provenance, version, path or checksum
status may be loaded merely to make a profile appear supported. See
`RELEASE_LICENSE_CLEARANCE.md` for deployment-level caveats.
