# Official Fixture Provenance

This register is documentation for the authoritative fixtures used by INVOXA
tests. It does not establish legal validation or PDF/A conformance.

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

- OpenPeppol publishes official UBL examples and validation-unit files, but the
  repository did not provide a clear redistribution license in this fixture
  review. INVOXA uses the EUPL-licensed EN 16931 repository fixtures for its
  common UBL/CII tests and records OpenPeppol separately as profile evidence.
- Facturae: the official portal could not be retrieved reliably during this
  phase; no Facturae fixture or parser is claimed.
- No PDF/A-3 Factur-X/ZUGFeRD fixture is bundled. Generic CII parsing does not
  establish an embedded-XML or PDF/A-3 profile.
- No official XSD or Schematron artifact is bundled; fixture parsing is
  expressly separate from validation.
