# Official Fixture Provenance

This register is documentation for the authoritative fixtures used by INVOXA
tests. It does not establish legal validation or PDF/A conformance.

The machine-enforced inventory is
[`backend/tests/fixtures/fixture_manifest.json`](../../backend/tests/fixtures/fixture_manifest.json).
It covers every tracked XML test fixture with a repository SHA-256, source and
publisher where known, release, retrieval date when recorded, license/usage
status, provenance class, invoice type, and covered regression stages. It
currently records 15 official samples with verified source attribution, 4
authority samples whose fixture-specific redistribution status remains under
review, 4 modified derivatives, and 12 locally authored synthetic fixtures.
No fixture currently has unknown provenance. Retrieval dates are null where the
existing evidence did not preserve them. Provenance classification is separate
from both upstream byte identity and license/redistribution permission.

## Bundled official fixtures

| Fixture | Issuing organization | Specification/profile | Source URL | License/status | Bundled as |
|---|---|---|---|---|---|
| `en16931-ubl-example1.xml` | European Commission / Connecting Europe | EN 16931 UBL 2.1 example | [Official EN 16931 repository](https://github.com/ConnectingEurope/eInvoicing-EN16931/blob/master/ubl/examples/ubl-tc434-example1.xml) | Repository is licensed under EUPL 1.2. Preserve the repository license notice and its source attribution. | `backend/tests/fixtures/official/ubl/en16931-ubl-example1.xml` |
| `en16931-cii-example1.xml` | European Commission / Connecting Europe | EN 16931 CII example | [Official EN 16931 repository](https://github.com/ConnectingEurope/eInvoicing-EN16931/blob/master/cii/examples/CII_business_example_01.xml) | Repository is licensed under EUPL 1.2. Preserve the repository license notice and its source attribution. | `backend/tests/fixtures/official/cii/en16931-cii-example1.xml` |
| `IT01234567890_FPA01.xml` | Agenzia delle Entrate | FatturaPA FPA12, public administrations | [Official FatturaPA examples page](https://www.fatturapa.gov.it/it/norme-e-regole/documentazione-fattura-elettronica/formato-fatturapa/) | Public government example. A fixture-specific redistribution license is not stated on the source page; the archive is retained only as a provenance test fixture and must be reviewed before redistributing it as a product asset. | `backend/tests/fixtures/official/fatturapa/IT01234567890_FPA01.xml` |
| `IT01234567890_FPA02.xml` | Agenzia delle Entrate | FatturaPA FPA12, public administrations | [Official FatturaPA examples page](https://www.fatturapa.gov.it/it/norme-e-regole/documentazione-fattura-elettronica/formato-fatturapa/) | Public government example; fixture-specific redistribution terms remain unverified. | `backend/tests/fixtures/official/fatturapa/IT01234567890_FPA02.xml` |
| `IT01234567890_FPR01.xml` | Agenzia delle Entrate | FatturaPA FPR12, ordinary private invoice | [Official FatturaPA examples page](https://www.fatturapa.gov.it/it/norme-e-regole/documentazione-fattura-elettronica/formato-fatturapa/) | Public government example; fixture-specific redistribution terms remain unverified. | `backend/tests/fixtures/official/fatturapa/IT01234567890_FPR01.xml` |
| `IT01234567890_FPR02.xml` | Agenzia delle Entrate | FatturaPA FPR12, ordinary private invoice | [Official FatturaPA examples page](https://www.fatturapa.gov.it/it/norme-e-regole/documentazione-fattura-elettronica/formato-fatturapa/) | Public government example; fixture-specific redistribution terms remain unverified. | `backend/tests/fixtures/official/fatturapa/IT01234567890_FPR02.xml` |

The FatturaPA page identifies these examples as version 1.2 examples. They
do not prove the 1.2.3 or 1.2.4 patch-level XSD, SDI acceptance, or a
national business-rule result.

## Publisher-maintained sample not bundled

| Sample | Issuing organization | Source | Redistribution status |
|---|---|---|---|
| `ebinterface_6p1_sample_ecosio.xml` | AUSTRIAPRO / Austrian Chamber of Commerce, via the ebInterface standards repository | [Official WKO 6.1 page](https://www.wko.at/netzwerke/austriapro-ebinterface-aktuelle-version-xml-rechnungsstandard) and [publisher repository sample](https://github.com/austriapro/ebinterface-standards/blob/master/schemas/ebInterface6p1/samples/ebinterface_6p1_sample_ecosio.xml) | The repository has no clear root LICENSE file or fixture-specific redistribution notice in the inspected source. INVOXA therefore retains an independently authored synthetic ebInterface test fixture; it does not present the ecosystem sample as redistributed test evidence. |

## Research limitations

- The three Peppol 3.1.0 examples are byte-for-byte copies from the official
  OpenPeppol release tag and commit recorded in the fixture manifest. Their
  source package does not provide redistribution clearance; they remain sample
  evidence and do not enable Peppol profile validation. Belgian and Luxembourg
  country-rule fixtures are synthetic and are not Peppol conformance samples.
- The original KoSIT fixtures under `xrechnung/` are checksum-pinned samples.
  Their UBL files retain the source customization placeholder and are
  ambiguous; the CII sample does not identify a profile. They are not positive
  XRechnung conformance fixtures.
- Four files under `official/xrechnung/synthetic/` are modified derivatives:
  three replace the KoSIT placeholder with the exact XRechnung identifier,
  and the UBL Invoice derivative also adds `ActualDeliveryDate` for
  BR-DE-TMP-32. The manifest records each source fixture and modification.
  Their historical directory name does not make them official.
- Netherlands fixtures are recorded against the official testset commit and
  checksum verification in `NETHERLANDS_VALIDATION_TEST_REPORT.md`.
  Fixture-specific redistribution terms remain unestablished.
- The KSeF FA(3) sample source and exact SHA-256 are recorded in
  `POLAND_FA3_VALIDATION_TEST_REPORT.md`; the fixture-specific redistribution
  terms remain under review.
- Facturae: the official portal could not be retrieved reliably during this
  phase; no Facturae fixture or parser is claimed.
- No PDF/A-3 Factur-X/ZUGFeRD fixture is bundled. Generic CII parsing does not
  establish an embedded-XML or PDF/A-3 profile.
- Fixture provenance is separate from validator-artifact governance. The
  repository contains XSD and Schematron artifacts registered in the Phase 34
  manifest; license and runtime availability are enforced there. Their
  presence does not establish that a fixture is official or that every
  profile's validation stage is enabled.
- `synthetic/negative/` contains locally authored malformed-XML and
  unsupported-profile regression inputs. Inline XML payloads in unit tests
  are also synthetic and never official evidence.

`tests/conftest.py` validates fixture inventory completeness, source metadata,
safe paths, and checksums before tests run. Official-evidence tests use an
official-only fixture reader that rejects synthetic and modified-derivative
records.
