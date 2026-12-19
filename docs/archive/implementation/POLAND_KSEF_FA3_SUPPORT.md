# Poland KSeF FA(3) Support

INVOXA supports offline parsing and FA(3) XSD validation for the official KSeF FA(3) logical structure `1-0E`.

- Logical structure namespace: `http://crd.gov.pl/wzor/2025/06/25/13775/`
- Root: `Faktura`
- Schema: `schemat_FA(3)_v1-0E.xsd`
- Published: 25 June 2025
- Official API repository tag: `2.11.0`
- Commit: `2db2e8a6bd7f658063003608919c942ae77e1c27`

Supported stages:
- XML syntax
- FA(3) detection
- Dedicated FA(3) parsing
- Official FA(3) XSD validation
- Official XSD-derived code-list validation
- Reproducible correction invoice business rules
- PDF generation

Document variants:
- `VAT`, `ZAL`, `ROZ`, `UPR`
- `KOR`, `KOR_ZAL`, `KOR_ROZ`

Normalized completeness additions:
- VAT, exempt, reverse-charge and margin tax buckets
- Line net, gross, discount, tax, GTU, procedure and product identifiers
- Party NIP, VAT, EORI, GLN, customer ID, country and third-party roles
- Payment method, bank, SWIFT, paid state/date and bank account
- Delivery, purchase order and contract references
- Corrected and advance-invoice references

Not implemented:
- KSeF system submission
- Authentication
- Status polling
- Official KSeF acceptance
- FA(3) business-rule artifacts
- FA(3) code-list validation
