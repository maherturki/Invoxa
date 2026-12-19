# Official E-Invoicing Sources

**Evidence date:** 2026-12-10

This report records authoritative sources found for the audit. “UNVERIFIED” means the repository and official pages did not establish a redistribution-ready artifact package, not necessarily that the legislation or format is unknown.

## European Commission factsheets

| Country | Authority/source | Published/effective evidence | Technical/legal status |
|---|---|---|---|
| Germany | [EC eInvoicing — Germany](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108886/eInvoicing+in+Germany); [E-Rechnung-Bund](https://e-rechnung-bund.de/) | B2G since 2019; B2B receiving from 2025, issuing 2027/2028 phased | XRechnung/EN16931 and CIUS |
| France | [EC eInvoicing — France](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108885/eInvoicing+in+France); [Chorus Pro](https://portail.chorus-pro.gouv.fr/aife_csm) | B2B receiving 2026; issuing 2026/2027 phased | Factur-X, UBL 2.1, CII; Chorus Pro |
| Italy | [EC eInvoicing — Italy](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108890/eInvoicing+in+Italy); [Agenzia delle Entrate](https://www.agenziaentrate.gov.it/) | Mandatory B2G/B2B/B2C via SDI since 2019 | FatturaPA; FPA12/FPR12 |
| Poland | [EC eInvoicing — Poland](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108896/eInvoicing+in+Poland); [KSeF](https://ksef.podatki.gov.pl/) | Mandatory phased rollout in 2026/2027 | KSeF FA(3) and PEF/Peppol |
| Romania | [EC eInvoicing — Romania](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108898/eInvoicing+in+Romania); [ANAF RO e-Factura](https://www.anaf.ro/) | B2G July 2022; B2B Jan 2024; B2C Jan 2025 | UBL 2.1/RO_CIUS |
| Belgium | [EC eInvoicing — Belgium](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108877/eInvoicing+in+Belgium); [Belgian e-invoicing portal](https://einvoice.belgium.be/en); [Belgian FPS Finance FAQ](https://einvoice.belgium.be/en/FAQ/specific-questions-about-e-invoicing) | B2B mandate effective 1 Jan 2026 | Peppol BIS 3.0 CIUS; no separate national CIUS. FPS Finance FAQ documents EUR VAT totals for foreign-currency invoices and reverse-charge clause text. |
| Croatia | [EC eInvoicing — Croatia](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108879/eInvoicing+in+Croatia); [FINA](https://www.fina.hr/digitalizacija-poslovanja/e-racun) | B2B implementation 2026/2027 | Croatian CIUS/eRačun; EN16931 |
| Greece | [EC eInvoicing — Greece](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108887/eInvoicing+in+Greece); [AADE/myDATA](https://www.aade.gr/) | B2B mandate effective Mar/Oct 2026 | EN16931/Peppol; myDATA reporting separate |
| Latvia | [EC eInvoicing — Latvia](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108891/eInvoicing+in+Latvia); [VID](https://www.vid.gov.lv/en) | B2G 2025; B2B 2028 | EN16931/eAddress; no national CIUS identified |
| Slovakia | [EC eInvoicing — Slovakia](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108899/eInvoicing+in+Slovakia); [Ministry of Finance](https://www.mfsr.sk/en/) | B2B planned 1 Jan 2027 | EN16931/Peppol; no separate national CIUS identified |
| Spain | [EC eInvoicing — Spain](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108901/eInvoicing+in+Spain); [AEAT](https://sede.agenciatributaria.gob.es/); [Facturae](https://administracionelectronica.gob.es/ctt/40) | Law 18/2022 established B2B mandate; exact rollout phases require official confirmation | Facturae; Crea y Crece; VeriFactu/SII separate |
| Slovenia | [EC eInvoicing — Slovenia](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108900/eInvoicing+in+Slovenia); [PPA](https://www.gov.si/en/state-authorities/bodies-within-ministries/public-payments-administration/) | B2G since 2015; B2B planned 2028 | e-SLOG 2.0/EN16931 |
| Bulgaria | [EC eInvoicing — Bulgaria](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108878/eInvoicing+in+Bulgaria); [Public Procurement Act](https://dv.parliament.bg/) | No current mandatory B2B mandate identified | EN16931; no Bulgarian national CIUS |
| Luxembourg | [EC eInvoicing — Luxembourg](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108893/eInvoicing+in+Luxembourg); [Guichet.lu public procurement](https://guichet.public.lu/en/entreprises/commerce/marches-publics/facturation/emission-facture-electronique-marche-public-contrat-concession.html) | B2G mandatory from 18 Mar 2023 | EN 16931-compliant e-invoices via Peppol; no separate national CIUS. Buyer/contract applicability is not inferable from invoice XML. |
| Ireland | [EC eInvoicing — Ireland](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108889/eInvoicing+in+Ireland); [Revenue](https://www.revenue.ie/); [OGP](https://www.gov.ie/en/office-of-government-procurement/) | B2B domestic planned Nov 2028 | Peppol BIS 3.0/EN16931 |

## Format and standards sources

| Standard/profile | Official source | Release/effective evidence | License/redistribution evidence |
|---|---|---|---|
| UBL 2.1 | [OASIS UBL 2.1](https://docs.oasis-open.org/ubl/os-UBL-2.1/UBL-2.1.html) | Standard 2013-11-04 | OASIS IPR; license status reviewed as required in repository, redistribution not fully established |
| UN/CEFACT CII D16B | [UN/CEFACT](https://unece.org/trade/uncefact); validation release at [ConnectingEurope/eInvoicing-EN16931 1.3.17](https://github.com/ConnectingEurope/eInvoicing-EN16931/releases/tag/validation-1.3.17) | D16B; EN16931 release effective 2026-11-15 in manifest | EUPL-1.2 package/license documented |
| EN 16931 UBL/CII | [European Commission artifact registry](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108974/Registry+of+supporting+artefacts+to+implement+EN16931); release 1.3.17 | 2026-11-15 | EUPL-1.2 |
| XRechnung 3.0.2 | [KoSIT versions and bundles](https://xeinkauf.de/xrechnung/versionen-und-bundles/) | 3.0 effective 2024-02-01; 3.0.2 bundle 2026-08-31 bugfix | Repository package: EUPL-1.2; confirm runtime/source package license |
| Factur-X 1.10/ZUGFeRD 2.6 | [FNFE-MPE Factur-X](https://fnfe-mpe.org/factur-x/) | Core 2.27.0; profile release 1.10/2.6 | BLOCKED: download disclaimer/terms require license review; no redistribution-cleared package |
| Peppol BIS Billing 3.0 | [Peppol specifications](https://docs.peppol.eu/poacc/billing/3.0/) | 3.0.22 selected through 2027-02-21; 3.1.0 published 2026-12-02 and mandatory from 2027-02-22 | BLOCKED: clear redistribution license/NOTICE absent for rules package |
| KSeF FA(3) | [KSeF portal](https://ksef.podatki.gov.pl/) | 1-0E | Official package provenance required for continued artifact updates; repository verifies checksums |
| SI-UBL/NLCIUS | [Logius e-facturen](https://www.logius.nl/diensten/e-factureren/) | 2.0.3.14 / 1.0.3.14 in manifest | Repository license status needs continued review |
| FatturaPA | [Agenzia delle Entrate — Fattura elettronica](https://www.agenziaentrate.gov.it/portale/aree-tematiche/fatturazione-elettronica) | FatturaPA 1.2; FPA12/FPR12 | Official XSD/license not pinned by runtime |
| ebInterface | [WKO ebInterface](https://www.wko.at/netzwerke/ebinterface) | 6.1 implementation | National XSD/license not pinned by runtime |
| Facturae | [Facturae CTT](https://administracionelectronica.gob.es/ctt/40) | Current version UNVERIFIED | BLOCKED: current official XSD, Schematron, fixture and license package not pinned |
| CIUS-PT | [Portal das Finanças](https://www.portaldasfinancas.gov.pt/); [eSPap](https://www.espap.gov.pt/) | Current release UNVERIFIED | BLOCKED in manifest: no authoritative artifact/package/license evidence |

## Existing repository provenance

Additional repository reports contain detailed checksum and license records:

- `NETHERLANDS_ARTIFACT_PROVENANCE.md`
- `FACTURX_ZUGFERD_ARTIFACT_PROVENANCE.md`
- `POLAND_FA3_ARTIFACT_PROVENANCE.md`
- `PORTUGAL_CIUS_PT_ARTIFACT_PROVENANCE.md`
- `SPAIN_FACTURAE_ARTIFACT_PROVENANCE.md`
- `DEPENDENCY_AND_LICENSE_AUDIT.md`
- `docs/validation/VALIDATION_ARTIFACT_LICENSE_REGISTER.md`
- `backend/tests/fixtures/official/LICENSES.md`

## Source-use limitations

- EC factsheets are regulatory summaries and can lag national technical releases.
- Authoritative format packages, checksums and license terms must be verified again for each release.
- Future 2027/2028/2030 dates are proposals/planned effective dates until the relevant legislation and implementation packages confirm details.
- A source URL or standard adoption does not grant redistribution rights or establish runtime artifact validity.
