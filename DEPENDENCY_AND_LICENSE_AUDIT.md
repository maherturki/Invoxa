# Dependency and License Audit

## Backend

Direct dependencies are pinned in `backend/pyproject.toml`. `pip check`
reported no broken requirements.

## Frontend

`package-lock.json` pins the resolved dependency tree. A production dependency
npm audit at the release audit found 0 vulnerabilities.

## Browser

Playwright 1.65.3 requires a matching Chromium installation. Native setup and
Docker setup install Chromium locally.

## Artifact licenses

- UBL 2.1: locally bundled, notice and redistribution status reviewed.
- CII D16B: locally bundled under the EUPL package provenance recorded for
  the repository release.
- EN 16931: bundled pinned XSLT, EUPL-1.2.
- XRechnung: Apache-2.0 KoSIT configuration plus recorded CEN/XRechnung notice
  and EUPL CEN rules.
- Peppol: unsupported; redistribution permissions and official build license
  were not established.
- Factur-X/ZUGFeRD: identification only; official validation package and PDF/A
  validator are not bundled.
- FatturaPA: official examples/parser only; national XSD is not bundled.
- ebInterface: parser only; official XSD redistribution was not established.

SaxonCHE 13.1.1 remains the runtime Schematron processor. Verify the selected
distribution and its commercial/deployment terms before any separate licensing
model is adopted.
