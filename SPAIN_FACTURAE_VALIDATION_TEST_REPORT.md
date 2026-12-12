# Spain Facturae Validation Test Report

Facturae 3.2.2 exact namespace/root identification and parser normalization are
covered by synthetic tests. Invoice/correction document classification,
corrected-invoice references, malformed/missing Invoice structures, unknown
elements and XML signature presence are covered.

XSD, business-rule and code-list validation remain `UNSUPPORTED` because no
official artifact package was pinned with authoritative provenance and
redistribution status. Signature presence is reported separately; signature
cryptographic verification remains unsupported and is never reported as passed.
