# INVOXA Known Limitations

## Profile and validation limitations

- Peppol 3.1.0 validation is unsupported.
- Factur-X/ZUGFeRD profile validation and PDF/A-3 conformance are unsupported.
- XRechnung CII CreditNote, CVD and unsupported Extension combinations are
  not claimed.
- FatturaPA and ebInterface national XSD/business validation is unsupported.
- CII CreditNote support for XRechnung is not claimed.

## Operational limitations

- Session storage is process-local.
- Deployment with multiple application workers requires shared session routing
  or shared storage.
- CORS origins must be configured for the production frontend/backend hosts.
- The frontend status section is an operational display, not a legal compliance
  verdict.

## Source preservation

The normalized model preserves unmapped fields where parser adapters explicitly
capture them. It is not a byte-for-byte XML round-trip model.

## Compliance limitations

A generated PDF is not proof of standards conformance, PDF/A-3 conformance,
national acceptance, or legal validity.
