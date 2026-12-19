# Peppol Validation and Belgium/Luxembourg Test Report

The test suite covers:

- Exact Profile 01 and Profile 02 identifier selection.
- UBL Invoice and CreditNote identification; Profile 02 CreditNote rejection.
- Missing/contradictory identifiers and generic UBL non-classification.
- Release selection at 2026-12-12, 2027-02-21, and the 2027-02-22 transition.
- The Peppol rule and code-list stages remain `UNSUPPORTED`; no Peppol
  artifact is executed or represented as a successful profile result.
- Belgian domestic synthetic Invoice and CreditNote cases, each with a
  positive and a negative VAT currency/reverse-charge clause example.
- Luxembourg public-procurement-context synthetic Invoice; no national CIUS
  is inferred from buyer country alone.

Official OpenPeppol 3.1.0 sample checksums remain pinned. They are identification
fixtures, not conformance passes. Full Peppol rules/code-list positive and
negative conformance cannot be claimed while artifact redistribution is
blocked.
