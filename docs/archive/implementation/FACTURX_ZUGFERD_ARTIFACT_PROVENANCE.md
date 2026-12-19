# Factur-X / ZUGFeRD Artifact Provenance

Official release evidence:

- FeRD ZUGFeRD 2.6 information package, published December 2026
- Factur-X 1.10.0, published 2026-12-08 and effective 2027-01-04
- Current Factur-X CII syntax: D25A-1
- Mustang reference tag: `core-2.27.0`
- Mustang commit: `41bbf47dcd72590bb01e8308ae3defaeb8134d64`
- Mustang repository license: Apache-2.0

The official profile package provides per-profile XSD/Schematron artifacts,
but access is gated by a request form and its published disclaimer/terms.
Public download availability and the Apache license of Mustang do not establish
permission to redistribute the official package. Exact profile field rules and
document-type coverage have not been independently established without that
package.

Decision: `BLOCKED_LICENSE_REVIEW` / `BLOCKED_MISSING_PROVENANCE` for runtime
registration. No Factur-X/ZUGFeRD-specific XSD or Schematron is loaded. Generic
CII parsing is not profile validation. Profile URNs do not uniquely identify
the release; PDF/A-3 conformance is not checked.

Official references:

- https://fnfe-mpe.org/factur-x/
- https://www.ferd-net.de/
