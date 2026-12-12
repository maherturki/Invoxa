# Poland FA(3) Validation Test Report

The official Ministry of Finance FA(3) example package was downloaded from the gov.pl attachment.

Pinned positive fixture:

- `FA_3_Przykład_1.xml`
- Stored as `FA3-1-0E-positive.xml`
- SHA-256: `5FEC107E5415C91B357C89A523EC433E75A4D55DFB872B383B5964C7D8896D20`

The fixture is detected with the exact namespace and header `FA (3)` / `1-0E`, parsed into the normalized model, and accepted by the pinned official XSD package.

Validation stages:
- Syntax parsing
- Official FA(3) XSD package
- XSD-derived code-list validation
- Reproducible correction business rules

The positive fixture passes XSD, code-list and ordinary-invoice business stages.
