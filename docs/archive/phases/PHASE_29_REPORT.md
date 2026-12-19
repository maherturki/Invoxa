# Phase 29 — Czech Republic: ISDOC

## Executive decision

**IMPLEMENTED WITH LIMITATIONS**

ISDOC 6.0.2 detection, parsing and official XSD validation are implemented for synthetic Invoice and CreditNote documents. ISDOC.PDF extraction and cryptographic signature verification are not implemented. Official Schematron rules are bundled but not executed as XSLT2 rules because a verified runnable XSLT package is unavailable.

## Official evidence

- Official stable release: ISDOC 6.0.2, dated 23 March 2022.
- Official distribution: `isdoc-schema-6.0.2-20220323.zip`.
- Official repository commit: `b58634614c3201e1ac0c673a5e4a11b639bd4c38`.
- Standard namespace: `http://isdoc.cz/namespace/2013`.
- Root: `<Invoice>`.
- Document types include Invoice, CreditNote, DebitNote, AdvanceInvoice and SimplifiedTaxDocument.

## Implemented

- Exact namespace/root/version detection.
- Dedicated ISDOC 6.0.2 parser.
- Invoice and CreditNote normalized-model mapping.
- Standard and digital-signature XSD structural validation.
- Signed XML presence detection.
- API and frontend fields.
- PDF rendering through the existing normalized-model pipeline.

## Unsupported or limited

- Schematron execution is not claimed.
- Cryptographic signature verification is unsupported.
- ISDOC.PDF embedded-XML extraction is not implemented.
- PDF/A-3 conformance is not verified.
- No official ISDOC XML examples were included; the test fixtures are synthetic.

## Artifact hashes

| Artifact | SHA-256 |
|---|---|
| Invoice XSD | `FB5DE36FE7B5517ACB8AA0C7950D91F8E28910E63B8CDCAAF7DB0B0F4F0420BB` |
| Digital-signature XSD | `B09F376DC8D5E1D87E29337B7B2FD0FF557FEA52A4C7E41699479094F781860E` |
| XMLDSIG core XSD | `04978059954710F5A7F02CD07550B38DD86F57789E3BDF5C7B218EE762D9353C` |
| Schematron source | `A992AE3DE6432B01D8C27CA86A10FF33B20A2EFE9B5F88C9948D2479F2972CE3` |

## Synthetic fixture hashes

- Invoice: `3A0996A412A140BB96C6B7CC76233E7EEA314E9122E62F448983F264C97DBC76`
- CreditNote: `D816A3305EDA1C64FDB824C43C54BED03EFA50F6C11C145B93A85809207F23E9`

## Test and smoke results

- Full backend pytest suite: 104 tests passed.
- Ruff: passed.
- `pip check`: passed.
- Frontend ESLint: passed.
- Frontend Vitest: 18 tests passed.
- Frontend production build: passed.
- Live API: synthetic Invoice and CreditNote conversion both passed XSD and detection stages.
- Real PDF: a 53,446-byte PDF was generated from the ISDOC invoice session.
