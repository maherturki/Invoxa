# Phase 32 - Romania RO_CIUS/e-Factura

## Outcome

**IMPLEMENTED WITH LIMITATIONS**

- Exact UBL RO_CIUS 1.0.1 CustomizationID detection is implemented.
- Generic UBL parsing remains available for identified Romanian documents.
- Romanian national Schematron, code-list and CII 16B validation remain unsupported.
- ANAF submission, OAuth, signature verification, acceptance and receipt polling are outside scope.

## Verified Identifier

```text
urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:1.0.1
```

The older `RO_CIUS:1.0.0.2021` identifier is not treated as an exact match.

## Validation Boundary

UBL document syntax and EN 16931 baseline validation may continue to run through the existing generic UBL stages. The dedicated `rocius_status` stage is `UNSUPPORTED` until a source-pinned, license-cleared Romanian package is available.

No claim is made about:

- ANAF acceptance
- Romanian CII national conformance
- Romanian electronic-signature validity
- Transmission status or government receipt

## Tests

A synthetic UBL fixture with the exact Romanian identifier verifies:

- Romanian/Country detection
- Exact RO_CIUS format/profile identification
- `UNSUPPORTED` national-rule status
- Explicit blocker information
