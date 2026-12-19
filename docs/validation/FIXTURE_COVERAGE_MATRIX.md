# Fixture Provenance and Regression Coverage

The enforced inventory is
[`fixture_manifest.json`](../../backend/tests/fixtures/fixture_manifest.json).
It records a stable ID and repository SHA-256 for every XML fixture, its
source/publisher/release where known, retrieval date when recorded, license
and usage status, provenance class, invoice type, and regression stages.
`tests/conftest.py` validates the manifest before tests run and rejects unsafe
paths, missing or unregistered XML files, duplicate IDs/paths, malformed
metadata, and checksum drift. Official-evidence tests must read fixtures via
`read_fixture(..., require_official=True)`; synthetic and modified files cannot
pass that gate.

The repository SHA-256 pins the bytes currently used by tests. It is not
automatically an upstream checksum. `upstream_checksum_verified` distinguishes
verified byte-for-byte upstream copies from source-attributed fixtures whose
upstream digest was not retained. `retrieved_at` is null where the existing
records do not establish a date; no date is inferred from a report's evidence
cut-off.

## Fixture inventory

| Fixture | Profile / version / document type | Provenance | Stages covered | Positive / negative coverage | License and usage limitation |
|---|---|---|---|---|---|
| `official/ubl/en16931-ubl-example1.xml` | EN 16931 UBL 2.1 / Invoice | Verified official sample attribution; upstream digest not retained | Detection, parser, XSD gate, Schematron, normalized model, PDF | Positive sample; UBL XSD is explicitly blocked | EUPL-1.2; retain attribution and notice |
| `official/eslog/e-SLOG-2.0-August-2020-invoice.xml` | e-SLOG 2.0 / Invoice | Verified official GZS/EPOS sample; upstream digest verified | Detection, parser, XSD, business rules, code lists, normalized model, PDF | Positive official example | GZS published-use terms; schema edits prohibited |
| `official/cii/en16931-cii-example1.xml` | EN 16931 CII D16B / Invoice | Verified official sample attribution; upstream digest not retained | Detection, parser, XSD, Schematron, normalized model, PDF | Positive sample; mutated XML has a negative XSD regression | EUPL-1.2; retain attribution and notice |
| `official/fatturapa/IT01234567890_FPA01.xml` | FatturaPA FPA12 1.2 / Invoice | Official authority sample | Detection, parser, normalized model, PDF | Positive sample; mutations test unsupported codes and credit-note mapping | Fixture-specific redistribution terms not stated; use remains under review |
| `official/fatturapa/IT01234567890_FPA02.xml` | FatturaPA FPA12 1.2 / Invoice | Official authority sample | Detection, parser, normalized model | Positive sample | Fixture-specific redistribution terms not stated; use remains under review |
| `official/fatturapa/IT01234567890_FPR01.xml` | FatturaPA FPR12 1.2 / Invoice | Official authority sample | Detection, parser, normalized model, PDF | Positive sample; separate negative fixture not available | Fixture-specific redistribution terms not stated; use remains under review |
| `official/fatturapa/IT01234567890_FPR02.xml` | FatturaPA FPR12 1.2 / Invoice | Official authority sample | Detection, parser, normalized model | Positive sample | Fixture-specific redistribution terms not stated; use remains under review |
| `official/ksef/FA3-1-0E-positive.xml` | KSeF FA(3) 1-0E / Invoice | Official Ministry sample; upstream SHA-256 verified | Detection, parser, XSD, code-list availability, normalized model | Positive XSD sample; unsupported schema-version mutation is tested | Fixture-specific redistribution terms require review; code-list checks are `NOT_RUN` |
| `official/nlcius/SI-UBL-2.0_ok_minimal.xml` | SI-UBL 2.0.3.14 / Invoice | Official testset; upstream digest verified | Detection, parser, XSD gate, Schematron, normalized model | Positive sample | Fixture redistribution terms were not established |
| `official/nlcius/SI-UBL-2.0_creditnote_ok.xml` | SI-UBL 2.0.3.14 / CreditNote | Official testset; upstream digest verified | Detection, parser, XSD gate, Schematron, normalized model | Positive sample | Fixture redistribution terms were not established |
| `official/nlcius/SI-UBL-2.0_gaccount_ok.xml` | SI-UBL 2.0.3.14 / G-account Invoice | Official testset; upstream digest verified | Detection, parser, XSD gate, Schematron, normalized model | Positive extension sample | Fixture redistribution terms were not established |
| `official/nlcius/SI-UBL-2.0_BR-NL-36_warning.xml` | SI-UBL 2.0.3.14 / Invoice | Official testset; upstream digest verified | Detection, parser, XSD gate, Schematron | Official warning case; BR-NL-36 must remain a warning | Fixture redistribution terms were not established |
| `official/nlcius/NLCIUS-CII_ok_example.xml` | NLCIUS-CII 1.0.3.14 / Invoice | Official testset; upstream digest verified | Detection, parser, XSD, Schematron, normalized model | Positive sample | Fixture redistribution terms were not established |
| `official/nlcius/NLCIUS-CII_warning_BR-NL-36_example.xml` | NLCIUS-CII 1.0.3.14 / Invoice | Official testset; upstream digest verified | Detection, parser, Schematron | Official warning case; BR-NL-36 must remain a warning | Fixture redistribution terms were not established |
| `official/peppol/peppol-bis-3.1.0-base-example.xml` | OpenPeppol release 3.1.0 sample / Profile 01 Invoice | Official OpenPeppol sample; upstream digest verified | Detection, parser, XSD gate, Schematron gate | Identified sample; current validation selects 3.0.22 until 2027-02-22; profile validation remains unsupported | BIS rules redistribution not cleared |
| `official/peppol/peppol-bis-3.1.0-creditnote.xml` | OpenPeppol release 3.1.0 sample / Profile 01 CreditNote | Official OpenPeppol sample; upstream digest verified | Detection, parser, XSD gate, Schematron gate | Identified sample; profile validation remains unsupported | BIS rules redistribution not cleared |
| `official/peppol/peppol-bis-3.1.0-profile02-invoice.xml` | OpenPeppol release 3.1.0 sample / Profile 02 Invoice | Official OpenPeppol sample; upstream digest verified | Detection, parser, XSD gate, Schematron gate | Identified sample; profile validation remains unsupported | BIS rules redistribution not cleared |
| `synthetic/peppol/be-domestic-invoice-positive.xml` | Belgian domestic Peppol Profile 01 / Invoice | Locally authored synthetic | Detection, parser, code-list gate, country rules | EUR VAT total and reverse-charge note checks pass; Peppol rules remain blocked | Internal synthetic test data; not a full Peppol-conformant invoice |
| `synthetic/peppol/be-domestic-invoice-negative.xml` | Belgian domestic Peppol Profile 01 / Invoice | Locally authored synthetic | Detection, parser, code-list gate, country rules | Negative: missing EUR VAT total and reverse-charge VAT clause | Internal synthetic test data; not a full Peppol-conformant invoice |
| `synthetic/peppol/be-domestic-creditnote-positive.xml` | Belgian domestic Peppol Profile 01 / CreditNote | Locally authored synthetic | Detection, parser, code-list gate, country rules | EUR VAT total and reverse-charge note checks pass; Peppol rules remain blocked | Internal synthetic test data; not a full Peppol-conformant credit note |
| `synthetic/peppol/be-domestic-creditnote-negative.xml` | Belgian domestic Peppol Profile 01 / CreditNote | Locally authored synthetic | Detection, parser, code-list gate, country rules | Negative: missing EUR VAT total and reverse-charge VAT clause | Internal synthetic test data; not a full Peppol-conformant credit note |
| `synthetic/peppol/lu-public-procurement-invoice.xml` | Luxembourg public-procurement-context Peppol Profile 01 / Invoice | Locally authored synthetic | Detection, parser, Schematron gate, country rules | No separate national CIUS inferred; public-contract status remains outside XML validation | Internal synthetic test data; not a full Peppol-conformant invoice |
| `official/xrechnung/xrechnung-3.0.2-ubl-invoice.xml` | XRechnung 3.0.2 / UBL Invoice with unresolved source placeholder | Untouched KoSIT sample; upstream digest verified | Detection, parser, XSD gate, Schematron gate | Ambiguous placeholder; not an identified positive XRechnung fixture | Apache-2.0 source project; preserve notices |
| `official/xrechnung/xrechnung-3.0.2-ubl-creditnote.xml` | XRechnung 3.0.2 / UBL CreditNote with unresolved source placeholder | Untouched KoSIT sample; upstream digest verified | Detection, parser, XSD gate, Schematron gate | Ambiguous placeholder; not an identified positive XRechnung fixture | Apache-2.0 source project; preserve notices |
| `official/xrechnung/xrechnung-3.0.2-cii-invoice.xml` | XRechnung 3.0.2 source sample / CII Invoice; profile identifier absent | Untouched KoSIT sample; upstream digest verified | Detection, parser, XSD gate, Schematron gate | Generic profile not identified; not counted as positive XRechnung validation | Apache-2.0 source project; preserve notices |
| `official/xrechnung/synthetic/xrechnung-3.0.2-ubl-invoice-cius-positive.xml` | XRechnung 3.0.2 / UBL Invoice | Modified KoSIT derivative | Detection, parser, XSD gate, Schematron gate, normalized model | Positive identification/parsing only; runtime CIUS/XSD blocked | Apache-2.0 source project; local changes are recorded and are not an untouched official sample |
| `official/xrechnung/synthetic/xrechnung-3.0.2-ubl-creditnote-cius.xml` | XRechnung 3.0.2 / UBL CreditNote | Modified KoSIT derivative | Detection, parser, XSD gate, Schematron gate, normalized model | Positive identification/parsing only; runtime CIUS/XSD blocked | Apache-2.0 source project; local changes are recorded and are not an untouched official sample |
| `official/xrechnung/synthetic/xrechnung-3.0.2-cii-invoice-cius.xml` | XRechnung 3.0.2 / CII Invoice | Modified KoSIT derivative | Detection, parser, XSD gate, Schematron gate, normalized model | Positive identification/parsing only; runtime CIUS/XSD blocked | Apache-2.0 source project; local changes are recorded and are not an untouched official sample |
| `official/xrechnung/synthetic/xrechnung-3.0.2-cii-creditnote-cius.xml` | XRechnung 3.0.2 / CII CreditNote | Modified KoSIT derivative | Detection, parser, XSD gate, Schematron gate, normalized model | Positive identification/parsing only; runtime CIUS/XSD blocked | Apache-2.0 source project; local changes are recorded and are not an untouched official sample |
| `synthetic/ebinterface/ebinterface-6.1-invoice.xml` | ebInterface 6.1 / Invoice | Locally authored synthetic | Detection, parser, normalized model | Synthetic positive parse | Internal synthetic test data; no official ebInterface sample or XSD is bundled |
| `synthetic/facturae/facturae-3.2.2-identification.xml` | Facturae 3.2.2 / Invoice root | Locally authored synthetic | Detection | Identified; parser and validation remain unsupported | Internal synthetic test data; not authority evidence |
| `synthetic/facturx/factur-x-1.10-basic-cii.xml` | Factur-X 1.10 BASIC / Invoice | Locally authored synthetic | Detection, parser, profile-validation gate, normalized model | Profile identified and generic CII parsed; profile rules unsupported | Internal synthetic test data; no official Factur-X conformance fixture is bundled |
| `synthetic/facturx/zugferd-2.6-basicwl-cii.xml` | ZUGFeRD 2.6 BASIC WL / Invoice | Locally authored synthetic | Detection, parser, profile-validation gate, normalized model | Profile identified and generic CII parsed; profile rules unsupported | Internal synthetic test data; no official ZUGFeRD conformance fixture is bundled |
| `synthetic/generic/cii-d16b-invoice.xml` | Generic CII D16B / Invoice | Locally authored synthetic | Detection, parser, normalized model | Positive generic syntax; no national profile inferred | Internal synthetic test data; not authority evidence |
| `synthetic/generic/ubl-2.1-invoice.xml` | Generic UBL 2.1 / Invoice | Locally authored synthetic | Detection, parser, XSD gate, normalized model | Positive generic syntax; no national profile inferred; UBL XSD remains license-blocked | Internal synthetic test data; not authority evidence |
| `synthetic/eslog/e-SLOG-2.0-synthetic-invoice.xml` | e-SLOG 2.0 / Invoice | Locally authored synthetic | Detection, parser, XSD gate, normalized model | Synthetic positive parse; national XSD unavailable | Internal synthetic test data; not authority evidence |
| `synthetic/isdoc/ISDOC-6.0.2-synthetic-invoice.xml` | ISDOC 6.0.2 / Invoice | Locally authored synthetic | Detection, parser, XSD, normalized model | Synthetic positive parse and XSD | Internal synthetic test data; not authority evidence |
| `synthetic/isdoc/ISDOC-6.0.2-synthetic-credit-note.xml` | ISDOC 6.0.2 / CreditNote | Locally authored synthetic | Detection, parser, XSD, normalized model | Synthetic positive parse and XSD | Internal synthetic test data; not authority evidence |
| `synthetic/rocius/RO_CIUS-1.0.1-synthetic-invoice.xml` | RO_CIUS 1.0.1 / Invoice | Locally authored synthetic | Detection, parser, Schematron gate, normalized model | Identification/parsing positive; national validation unsupported | Internal synthetic test data; not authority evidence |
| `synthetic/negative/malformed-xml.xml` | Generic UBL 2.1 / malformed document | Locally authored synthetic negative | Detection, parser, XSD | Negative: malformed XML is unrecognized | Internal synthetic test data; not authority evidence |
| `synthetic/negative/unsupported-ubl-profile.xml` | Generic UBL 2.1 / unsupported vendor profile | Locally authored synthetic negative | Detection, parser, Schematron gate | Negative: unknown profile is retained and never selected | Internal synthetic test data; not authority evidence |

## Test separation and execution

The backend tests are independently selectable by stage marker:

| Stage | Marker | Test module(s) |
|---|---|---|
| Fixture inventory, provenance and checksums | `fixture_governance` | `tests/unit/test_fixture_governance.py` |
| Detection and profile resolution | `detection` | `tests/unit/test_profile_resolution.py`, `tests/unit/test_fixture_regression.py`, and `tests/unit/test_fixture_governance.py` |
| Format parsing | `parser` | `tests/unit/test_format_parsers.py` and `tests/unit/test_fixture_regression.py` |
| XML Schema | `xsd` | `tests/unit/test_validation.py` |
| Schematron/profile rules | `schematron` | `tests/unit/test_validation.py` |
| Code-list stage availability | `code_list` | `tests/unit/test_validation.py` |
| Normalized model semantics | `normalized_model` | `tests/unit/test_format_parsers.py` and `tests/unit/test_fixture_regression.py` |
| PDF rendering | `pdf` | `tests/unit/test_pdf_rendering.py` |

Run a stage with `python -m pytest -m <marker>` from `backend/`, or run the
complete regression suite with `python -m pytest`.

## Coverage limits

-   The fixture manifest pins every tracked XML asset but does not claim that a
  local checksum proves upstream identity. Source digest verification is
  separately recorded and remains unknown for the EN 16931 and FatturaPA
  samples.
- Existing official fixtures are retained in place. No new official samples
  were copied. FatturaPA, NLCIUS/SI-UBL and Peppol fixture redistribution
  terms remain unclear; the manifest records those restrictions.
- The KoSIT originals have unresolved placeholders or no XRechnung profile
  identifier. The four derivative fixtures replace the placeholder, and the
  positive UBL invoice derivative also adds `ActualDeliveryDate`; they are not
  counted as untouched official evidence.
- No official negative fixture was established for FatturaPA, KSeF, XRechnung,
  or Peppol. Their negative paths use explicit mutations or synthetic data.
  Netherlands warning/profile negatives use the identified publisher samples.
- KSeF FA(3) code-list validation is not implemented (`NOT_RUN`). XRechnung
  CIUS/XSD and Peppol profile/code-list stages remain blocked by licensing;
  test fixture coverage does not change those runtime states.
- Inline XML byte strings in unit tests are synthetic inputs defined at their
  call sites, not separately sourced fixtures or official evidence.
