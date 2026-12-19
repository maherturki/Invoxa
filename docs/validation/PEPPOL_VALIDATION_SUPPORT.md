# Peppol BIS Billing Validation Support

## Selection and profile identification

As of 2026-12-12, release 3.0.22 is selected as the latest published release.
OpenPeppol published release 3.1.0 on 2026-12-02 and made it mandatory from
2027-02-22. The selector uses 3.0.22 through 2027-02-21 and selects 3.1.0
from 2027-02-22. OpenPeppol does not state a separate mandatory date for
3.0.22.

The exact customization identifier is:

`urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0`

Profile 01 (`urn:fdc:peppol.eu:2017:poacc:billing:01:1.0`) supports UBL
Invoice and CreditNote. Profile 02
(`urn:peppol:bis:billing_with_response`) supports UBL Invoice only. CII is
excluded. The shared adapter uses the existing UBL parser; it does not create
a second syntax parser.

## Validation gates

- XML syntax, UBL XSD, and EN 16931 are distinct results.
- Peppol rule and Peppol code-list statuses are `UNSUPPORTED`.
- The selected release and artifact version are exposed, but no Peppol
  validator artifact is recorded as executed.
- The exact OpenPeppol documentation says the BIS may not be modified,
  redistributed, sold, or repackaged without prior consent. No separate
  validation-rule package with cleared redistribution terms and a verified
  license/NOTICE was established. No artifact is bundled or executed.
- Generic UBL or EN 16931 success does not imply Peppol success.

UBL XSD artifacts have a separate OASIS license gate. This is not a
Peppol-specific XSD failure.

## Country results

Belgium has no separate national CIUS. Verified domestic BE-to-BE UBL rules
require an EUR VAT total for non-EUR invoices and a VAT clause in an invoice
Note or TaxExemptionReason text for reverse-charge category AE. These are
implemented in the country-specific stage for Invoice and CreditNote.

Luxembourg's public procurement mandate requires EN 16931-compliant invoices;
Peppol is the operating model and there is no separate national CIUS. XML
does not identify the buyer's public-sector/contract status, so no additional
Luxembourg rule is inferred.

See [Peppol country coverage](PEPPOL_SUPPORT.md) and the official source links
there for the full applicability notes.
