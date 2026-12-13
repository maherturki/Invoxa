# European Validation Artifact Catalog

**Evidence date:** 2026-12-10

The runtime artifact manifest is maintained in
`backend/app/validation/artifact_manifest.json` and is checked for metadata,
path safety and SHA-256 integrity. It does not change the existing profile
support boundaries.

## Classification

- **VERIFIED_REDISTRIBUTABLE**: source, commit/tag, checksum and license are evidenced.
- **OFFICIAL_REDISTRIBUTION_UNCLEAR**: official source exists but reuse terms are unclear.
- **RESTRICTED**: redistribution or runtime use is not established.
- **UNAVAILABLE**: official machine-readable package could not be identified.

## Catalog

| Family/artifact | Country/profile | Version/source | License/classification | INVOXA runtime |
|---|---|---|---|---|
| UBL 2.1 schema | Cross-Europe | OASIS UBL 2.1 | OFFICIAL_REDISTRIBUTION_UNCLEAR, OASIS notice review required | Bundled |
| CII D16B XSD | EN 16931 | ConnectingEurope tag `validation-1.3.17`, commit `6e35e0ab8...` | EUPL-1.2; VERIFIED/redistribution recorded | Bundled |
| EN 16931 UBL/CII XSLT | EN 16931 | 1.3.17 | EUPL-1.2 | Bundled |
| XRechnung configuration | Germany | KoSIT `v2026-08-31`, commit `b436fc4b...`; XSLT 2.6.0 | Apache-2.0/CEN/EUPL components; commercial review required for redistribution | Bundled |
| Peppol 3.1.0 rules and code lists | Cross-border | Tag `3.1.0`, commit `35f81dfd97a01043af84e4c546686fd6ff824877` | LICENSE_REVIEW_REQUIRED; no clear repository LICENSE/NOTICE/redistribution evidence | Not bundled |
| Factur-X 1.09.2/ZUGFeRD 2.5.2 | France/Germany | 2026-08-04 joint release | Gated package; redistribution unclear | Not bundled |
| Factur-X 1.10/ZUGFeRD 2.6 | France/Germany | 2026-12-08, effective 2027-01-04 | Official package gated by disclaimer/terms; archive/checksum unverified | Not bundled |
| FatturaPA XSD | Italy | 1.2.3 technical release 1.4; SHA-256 `152944F6EEF9F5D69EF6E955EE173B32142B00A8C1C5222FC97DFAB5910E8A8C` | Official public download; redistribution unclear | Local acquisition script available; runtime opt-in only; not bundled |
| ebInterface 6.1 XSD | Austria | Master commit `f7e4e4e...` | Official source; clear repository notice/license not established | Not bundled |
| KSeF FA(3) | Poland | 2025-06-25 | Official but exact redistribution/rules not verified | Unavailable for runtime |
| Facturae | Spain | 3.2.x namespace seen; exact release unverified | Official package download/license unverified | Unavailable |
| NLCIUS/SI-UBL | Netherlands | 2026-11-27 | Pinned MIT/Apache-derived package verified | CLEARED |
| KSeF FA(3) 1-0E | Poland | API tag `2.11.0`, commit `2db2e8a6...` | MIT, XSD and dependencies pinned | CLEARED |
| OIOUBL/Danish Peppol CIUS | Denmark | OIOUBL 2.1 production; Danish Peppol CIUS 1.17.1 | OIOUBL package unreachable/license unverified | Unavailable |
| EHF | Norway | UNKNOWN_CURRENT | Package/provenance unknown; generic UBL/Peppol only | Unavailable |
| Finvoice/TEAPPSXML | Finland | Finvoice 3.0; TEAPPSXML 3.0 | Public documentation/mapping; exact pinned package/license/fixture evidence unavailable | Unavailable |
| Svefaktura 1.0 | Sweden | Legacy 1.0 | Official package/fixture/license unverified; not current | Legacy-only/Unavailable |
| CIUS-PT | Portugal | UNKNOWN_CURRENT | Official release/artifacts/fixtures unverified | Not bundled |
| ISDOC | Czechia | 6.0.2 archive, commit `b5863461...` | Permissive ISDOC distribution notice; XMLDSIG W3C notice separately recorded | XSD runtime-executed; selected official 6.0.2 Schematron rules execute directly; remaining source rules are not compiled end-to-end |
| e-SLOG | Slovenia | 2.0 (August 2020 invoice package) | GZS use terms and fixture are verified in the artifact manifest | Parser, XSD and independent business-rule/code-list subsets runtime-executed; no official Schematron |
| Croatian eRačun/HR CIUS | Croatia | 2026 rollout | Exact UBL/CII schema, validator, KPD list and license unpinned | Unavailable |
| RO_CIUS/RO e-Factura | Romania | Unknown | Exact package unknown | Unavailable |

## Fixture requirements

Future implementations must retain:

- Original filename.
- Original bytes or precise source commit.
- SHA-256 checksum.
- Syntax and document type.
- Profile.
- Release/effective date.
- Expected and actual XSD/Schematron outcome.
- Official versus synthetic/mutated label.
