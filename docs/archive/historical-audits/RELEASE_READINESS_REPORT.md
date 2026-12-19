# INVOXA Release Readiness Report

**Assessment: READY WITH LIMITATIONS**

INVOXA is suitable for a first limited release when the documented unsupported
profile, national XSD, PDF/A-3 and legal-compliance boundaries are preserved.

## Critical checks

- XML parsing disables DTD loading, entities and external network resolution.
- PDF rendering disables JavaScript, service workers and all network routes.
- Uploads are limited to 25 MB.
- Sessions use random UUID-derived directory names and expire after 30 minutes.
- Expired sessions and stale directories are cleaned locally.
- PDF responses use no-store cache headers.
- No database, cloud storage, account system or external document-processing
  API is implemented.
- No invoice-content logging was found in application code.
- Chromium concurrency and rendering timeout limits are enforced.

## Release blockers

No release-blocking implementation vulnerability was identified in the audited
code. The remaining profile and national validation gaps are release limitations
and must not be presented as compliance.

## Limited-release conditions

- Do not describe parsing as standards conformance.
- Do not describe PDF output as PDF/A-3 or legal acceptance.
- Do not present Peppol, Factur-X, FatturaPA or ebInterface national stages as
  passing when they are unsupported.
- Use one backend worker unless session routing and shared session storage are
  implemented.
