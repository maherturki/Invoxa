# Release License Clearance

## Playwright

**VERIFIED:** Playwright 1.65.3 is Apache-2.0 licensed. The Python package and
browser automation tooling may be redistributed subject to Apache-2.0 notice
and attribution requirements.

## Chromium

**REVIEW REQUIRED:** Chromium is installed as a managed Playwright binary.
Chromium is open-source and carries its own third-party notices. The exact
staging/production image should preserve Chromium and Playwright notices. Legal
review is required if the browser is redistributed inside a commercial image.

## SaxonCHE

**REVIEW REQUIRED:** The runtime is SaxonCHE 13.1.1. The `saxonche` wheel is
the open-source Home Edition API; commercial redistribution or a commercial
deployment model should be reviewed against Saxonica's terms. The package is
initialized with `license=False`; no commercial license key is bundled.

## Validation artifacts

- UBL 2.1: OASIS package; redistribution notices remain subject to OASIS terms.
- CII D16B: bundled package; EUPL provenance is recorded.
- EN 16931 1.3.17: EUPL-1.2.
- XRechnung 3.0.2: Apache-2.0/KoSIT and CEN/XRechnung notices; commercial
  redistribution of the package requires the documented third-party notice set.
- Peppol: **RESTRICTED/NOT APPLICABLE to runtime validation**. No validation
  package is bundled; exact machine-readable redistribution terms are unclear.
- Factur-X/ZUGFeRD: **RESTRICTED**. No official profile validation package is
  bundled.
- FatturaPA: **REVIEW REQUIRED**. Official public examples are parser fixtures;
  no national XSD is bundled.
- ebInterface 6.1: **REVIEW REQUIRED**. No official XSD is bundled and no clear
  repository NOTICE/license record was established.

No item marked review required may be represented as legally cleared solely
because source material is publicly available.
