# Test Fixture License and Provenance Notes

The authoritative, checksum-enforced inventory is in
[`../fixture_manifest.json`](../fixture_manifest.json). Directory names do
not establish provenance: files under `xrechnung/synthetic/` are recorded as
modified derivatives, not untouched official fixtures. The inventory includes
license/usage limitations and source dates only where they are documented.

The EN 16931 UBL and CII fixtures originate from the
ConnectingEurope/eInvoicing-EN16931 repository and are subject to EUPL 1.2.
Repository: <https://github.com/ConnectingEurope/eInvoicing-EN16931>.

The e-SLOG 2.0 invoice fixture originates unchanged from the official
August 2020 English package published by the Slovenian National eBusiness
Centre. The GZS published-use terms allow free use for electronic commerce;
schema editing is prohibited. The fixture is retained as an official example,
not as a claim of legal acceptance by every receiving system.

The FatturaPA XML files originate from the Agenzia delle Entrate public
FatturaPA examples page:
<https://www.fatturapa.gov.it/it/norme-e-regole/documentazione-fattura-elettronica/formato-fatturapa/>.
These are public government examples, but a fixture-specific redistribution
license is not stated on the source page. Do not treat their inclusion as legal
approval for broader redistribution or as an XSD/Schematron conformance package.

No ebInterface ecosystem fixture is copied here. See
`docs/validation/OFFICIAL_FIXTURE_PROVENANCE.md` for the license limitation.

The XRechnung source fixture instances under `xrechnung/` originate from the
official KoSIT validator configuration test suite at tag
`v2026-08-31`, commit `b436fc4bf05ad501ab5cbb4a53fdffee3d4e18be`. The suite
is part of the Apache-2.0 licensed KoSIT project. The three original XML
files directly under `xrechnung/` retain KoSIT's
`@xrechnung.spec.id@` placeholder byte-for-byte; they are samples, not
positive identified XRechnung fixtures.
Files under `xrechnung/synthetic/` replace the placeholder with the exact
XRechnung 3.0 CIUS ID and are synthetic processed test inputs. The UBL Invoice
mutation additionally adds `ActualDeliveryDate` to satisfy BR-DE-TMP-32.
These synthetic files must not be presented as official conformance fixtures.

The three Peppol 3.1.0 examples under `peppol/` are copied byte-for-byte from
the official OpenPeppol `3.1.0` repository examples. Their checksums are
recorded in the fixture manifest, along with the exact upstream tag and
commit. The repository provides no clear license or NOTICE file; they are
retained as examples only and are not claimed as redistribution-cleared
conformance fixtures. Peppol profile validation is unsupported and no Peppol
XSLT is bundled.

No Factur-X/ZUGFeRD official PDF or XML conformance fixture is bundled.
The PDF extraction tests use synthetic PDFs created locally. Extraction accepts
canonical attachment names or a noncanonical XML attachment with an exact
supported Factur-X profile URN (or a document-level `/AF` alternative with the
EN 16931 identifier); this does not establish D22B/D25A XSD, Schematron, or
PDF/A-3 conformance.

FatturaPA public XML examples remain parser/PDF fixtures, not XSD or SdI
acceptance fixtures. No FatturaPA 1.2.4 XSD is bundled because the source page
does not state a clear redistribution license.

ebInterface 6.1 is covered by a locally authored synthetic parser fixture.
No official ebInterface fixture or XSD is bundled. The official repository
commit audited was `f7e4e4ec8778b7da2bc3468ed976a396fa8b6b29`; no clear
LICENSE/NOTICE file was established for redistribution.

The static Factur-X/ZUGFeRD, Facturae, generic UBL/CII and negative XML assets
are synthetic, locally authored test data. They are not publisher samples or
profile-conformance evidence.
