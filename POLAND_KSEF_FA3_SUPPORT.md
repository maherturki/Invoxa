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
- PDF generation

Not implemented:
- KSeF system submission
- Authentication
- Status polling
- Official KSeF acceptance
- FA(3) business-rule artifacts
- FA(3) code-list validation
