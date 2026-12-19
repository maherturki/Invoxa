# European Country Coverage Inventory

**Country/regulatory evidence date:** 2026-12-10
**Runtime implementation recheck:** 2026-12-13

This inventory separates legal mandates from technical format support. It does not
establish that INVOXA supports a country or legal regime.

## Inclusion and status keys

- **EU27**: member state of the European Union.
- **EEA**: European Economic Area participant.
- **EFTA**: European Free Trade Association participant.
- **National format**: a format or platform-specific profile identified for a country.
- **Shared profile**: EN 16931, UBL, CII or Peppol used without a separate identified national XML syntax.

## European Union

| Country | ISO | EU/EEA | Authority/authority source | National/shared technical formats | Regulatory/technical status | INVOXA status | Evidence |
|---|---|---|---|---|---|---|---|
| Austria | AT | EU/EEA | Austrian Federal Ministry; WKO/AUSTRIAPRO | ebInterface 6.1; EN 16931; Peppol | ebInterface 6.1 parser exists; national XSD/business rules unverified | PARTIAL | [WKO](https://www.wko.at/netzwerke/austriapro-ebinterface-aktuelle-version-xml-rechnungsstandard); [e-Rechnung.gv.at](https://www.erb.gv.at/) |
| Belgium | BE | EU/EEA | FPS Finance; Belgian e-invoicing portal | Peppol BIS 3.0; EN 16931 | Shared Peppol identification and selected country-scope checks; no separate official national validator implemented | IDENTIFICATION/PARTIAL CHECKS | [Belgian portal](https://einvoice.belgium.be/en); [EC factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108877/eInvoicing+in+Belgium) |
| Bulgaria | BG | EU/EEA | National Revenue Agency | EN 16931; UBL/CII | No separate national CIUS identified in the existing snapshot | CORE STANDARD | [EC factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108878/eInvoicing+in+Bulgaria) |
| Croatia | HR | EU/EEA | Ministry of Finance; FINA | Croatian CIUS/eRačun; EN 16931 | B2B rollout began 2026; exact schemas/KPD/validator unpinned | BLOCKED | [FINA](https://www.fina.hr/digitalizacija-poslovanja/e-racun); [EC factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108879/eInvoicing+in+Croatia) |
| Cyprus | CY | EU/EEA | Ministry of Finance | EN 16931; Peppol BIS | Public procurement and optional exchange; no separate national CIUS identified in existing snapshot | PARTIAL PEPPOL IDENTIFICATION | [EC factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108880/eInvoicing+in+Cyprus) |
| Czechia | CZ | EU/EEA | Ministry of Finance; ISDOC maintainer | ISDOC 6.0.2; EN 16931; UBL | ISDOC 6.0.2 parser and verified XSD execute; pinned XSLT2 Schematron is not executed; signature validation unsupported | IMPLEMENTED WITH LIMITATIONS | [ISDOC](https://isdoc.cz/) |
| Denmark | DK | EU/EEA | SKAT; NemHandel; Danish Agency for Digital Government | OIOUBL 2.1 production; Danish Peppol CIUS | OIOUBL 3.0 cancelled; official OIOUBL package unpinned; Peppol CIUS 1.17.1 documented | NOT IMPLEMENTED | [NemHandel](https://www.nemhandel.dk/opdateringer-releases/) |
| Estonia | EE | EU/EEA | Estonian Tax and Customs Board; Ministry of Finance | EN 16931; legacy Estonian XML where permitted | No complete national implementation package established | NOT IMPLEMENTED | [EC factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108883/eInvoicing+in+Estonia) |
| Finland | FI | EU/EEA | Finnish Tax Administration; Finance Finland; Tieto | Finvoice 3.0; TEAPPSXML 3.0 | Distinct formats documented; pinned licensed runtime packages/fixtures unavailable | BLOCKED | [Finance Finland](https://www.finanssiala.fi/en/topics/finvoice-standard/) |
| France | FR | EU/EEA | DGFiP; AIFE; FNFE-MPE | Factur-X; UBL; CII; Chorus Pro | Factur-X hybrid attachment inspection and generic CII parsing; profile rules and approved-platform requirements are separate and unsupported | IDENTIFICATION/PARSING PARTIAL | [FNFE-MPE](https://fnfe-mpe.org/factur-x/); [Chorus Pro](https://portail.chorus-pro.gouv.fr/aife_csm) |
| Germany | DE | EU/EEA | Federal Ministry; KoSIT | XRechnung; Peppol; ZUGFeRD/Factur-X | XRechnung partial validation implemented | PARTIAL | [KoSIT](https://xeinkauf.de/xrechnung/); [Factur-X](https://fnfe-mpe.org/factur-x/) |
| Greece | GR | EU/EEA | AADE; KE.D | Peppol BIS; EN 16931; myDATA reporting | Separate invoice format and tax reporting obligations | NOT IMPLEMENTED/PEPPOL PARTIAL | [EC factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108887/eInvoicing+in+Greece) |
| Hungary | HU | EU/EEA | NAV | EN 16931; NAV real-time reporting | Reporting requirements do not prove an XML invoice parser mandate | NOT IMPLEMENTED | [NAV](https://nav.gov.hu/) |
| Ireland | IE | EU/EEA | Revenue; Office of Government Procurement | EN 16931; Peppol BIS | Public procurement and future B2B rollout require separate release selection | PARTIAL PEPPOL IDENTIFICATION | [OGP](https://www.gov.ie/en/office-of-government-procurement/) |
| Italy | IT | EU/EEA | Agenzia delle Entrate | FatturaPA FPA12/FPR12; FatturaEU UBL/CII | Parser implemented; national XSD/SdI validation unsupported | PARTIAL | [Agenzia delle Entrate](https://www.fatturapa.gov.it/) |
| Latvia | LV | EU/EEA | VID | EN 16931; eAddress | Future 2028 data-submission requirements require confirmation | NOT IMPLEMENTED | [EC factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108891/eInvoicing+in+Latvia) |
| Lithuania | LT | EU/EEA | State Tax Inspectorate; SABIS | EN 16931; Peppol; SABIS exchange | Public procurement and platform exchange; no complete national profile package | NOT IMPLEMENTED | [SABIS](https://sabis.lt/) |
| Luxembourg | LU | EU/EEA | Administration des contributions directes | EN 16931; Peppol | Public procurement and optional private exchange | PEPPOL IDENTIFICATION PARTIAL | [Guichet.lu](https://guichet.public.lu/) |
| Malta | MT | EU/EEA | Commissioner for Tax and Customs | EN 16931; Peppol | No separate verified national CIUS package | PEPPOL IDENTIFICATION PARTIAL | [EC factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108894/eInvoicing+in+Malta) |
| Netherlands | NL | EU/EEA | Logius; Belastingdienst | NLCIUS; SI-UBL; Peppol BIS | Pinned SI-UBL 2.0.3.14 / NLCIUS-CII 1.0.3.14 rules execute for tested combinations; other combinations remain unsupported | PARTIAL | [Logius](https://www.logius.nl/diensten/e-factureren/) |
| Poland | PL | EU/EEA | Ministry of Finance | KSeF FA(3); PEF/Peppol | FA(3) 1-0E parsing/XSD and local code-list/business-rule subsets; complete national rules and submission/acceptance unsupported | PARTIAL | [KSeF](https://ksef.podatki.gov.pl/) |
| Portugal | PT | EU/EEA | Autoridade Tributária; eSPap | CIUS-PT; EN 16931; SAF-T(PT) | CIUS-PT release/artifacts unverified; reporting is separate | NOT IMPLEMENTED | [AT](https://www.portaldasfinancas.gov.pt/); [eSPap](https://www.espap.gov.pt/) |
| Romania | RO | EU/EEA | ANAF | RO_CIUS; UBL 2.1; RO e-Factura | Exact current profile package and API rules require confirmation | NOT IMPLEMENTED | [ANAF](https://www.anaf.ro/) |
| Slovakia | SK | EU/EEA | Financial Administration; Ministry of Finance | Peppol BIS; EN 16931; future national solution | Future 2027 B2B mandate; exact launch CIUS/package unknown | PEPPOL IDENTIFICATION PARTIAL | [OpenPeppol](https://docs.peppol.eu/poacc/billing/3.0/) |
| Slovenia | SI | EU/EEA | Public Payments Administration | e-SLOG 2.0; EN 16931 | e-SLOG 2.0 parser, verified invoice XSD, and independent business-rule/code-list subsets execute; no official Schematron or signature verification | IMPLEMENTED WITH LIMITATIONS | [UJP](https://www.gov.si/drzavna-uprava/organi-v-sestavi/uprava-za-javna-placila/) |
| Spain | ES | EU/EEA | AEAT; Ministerio de Hacienda | Facturae; UBL/CII public-solution profile | Facturae parser/PDF rendering tested; current XSD, business-rule and signature validation blocked | PARSING PARTIAL | [AEAT](https://sede.agenciatributaria.gob.es/); [Facturae](https://administracionelectronica.gob.es/ctt/40) |
| Sweden | SE | EU/EEA | Swedish Tax Agency; National Agency for Public Procurement | Peppol BIS Billing 3; Svefaktura 1.0 legacy | SFTI recommends Peppol BIS; Svefaktura remains legacy/documented only | PEPPOL IDENTIFICATION PARTIAL | [SFTI](https://sfti.se/) |

## EFTA and wider European scope

| Country/jurisdiction | ISO | Status | National/shared formats | Authority | INVOXA status | Evidence |
|---|---|---|---|---|---|---|
| Iceland | IS | EEA/EFTA | EN 16931; Peppol; Icelandic tax-platform rules unknown | Iceland Revenue and Customs | NOT RESEARCHED FOR IMPLEMENTATION | [EC e-invoicing](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108000/eInvoicing) |
| Liechtenstein | LI | EEA/EFTA | EN 16931; Swiss/European exchange rules unknown | Tax administration | NOT RESEARCHED FOR IMPLEMENTATION | Official authority source to be confirmed |
| Norway | NO | EEA/EFTA | Peppol BIS; EHF | DFØ; Norwegian Tax Administration | DOCUMENTED ONLY; EHF is UBL/Peppol-based, no independent artifact stage | [DFØ](https://www.dfo.no/) |
| Switzerland | CH | EFTA/non-EU | Swiss QR-bill; EN 16931/Peppol market use; ZUGFeRD | Swiss federal tax/customs authorities | NOT IMPLEMENTED | [Federal Administration](https://www.admin.ch/) |
| United Kingdom | GB | Non-EU/EEA | EN 16931 market use; Peppol M11A historically; UK-specific VAT reporting | HMRC | NOT IMPLEMENTED | [HMRC](https://www.gov.uk/government/organisations/hm-revenue-customs) |
| Albania | AL | Candidate | National platform and format status unknown | Tax administration | NOT RESEARCHED | Official authority source required |
| Bosnia and Herzegovina | BA | Candidate | Federal entity-specific formats unknown | Indirect Taxation Authority | NOT RESEARCHED | Official authority source required |
| Kosovo | XK | Jurisdiction | Platform and format status unknown | Tax administration | NOT RESEARCHED | Official authority source required |
| Montenegro | ME | Candidate | National platform and format status unknown | Tax administration | NOT RESEARCHED | Official authority source required |
| North Macedonia | MK | Candidate | National platform and format status unknown | Public Revenue Office | NOT RESEARCHED | Official authority source required |
| Serbia | RS | Candidate | SEF platform; EN/UBL-related reporting requires exact research | Tax Administration | NOT RESEARCHED | Official authority source required |
| Moldova | MD | Candidate | National tax-platform format unknown | State Tax Service | NOT RESEARCHED | Official authority source required |
| Ukraine | UA | Candidate | Universal electronic invoices and tax-platform data reporting | State Tax Service | NOT RESEARCHED | Official authority source required |
| Belarus | BY | European state | National tax-platform requirements unknown | Tax authorities | NOT RESEARCHED | Official authority source required |
| Russia | RU | European/Asia state | National platform format and reporting unknown | Federal Tax Service | NOT RESEARCHED | Official authority source required |
| Turkey | TR | Candidate/jurisdiction | UBL-TR/EFatura and tax-platform reporting | Revenue Administration | NOT IMPLEMENTED | [GIB](https://www.gib.gov.tr/) |
| Armenia | AM | Geographically west-Asian/European association | National format unknown | State Revenue Committee | NOT RESEARCHED | Official authority source required |
| Azerbaijan | AZ | Geographically transcontinental | National format unknown | Tax authority | NOT RESEARCHED | Official authority source required |
| Georgia | GE | Geographically transcontinental | National format unknown | Revenue Service | NOT RESEARCHED | Official authority source required |
| Andorra | AD | Jurisdiction | European electronic-invoice ecosystem; exact national format unknown | Andorran Tax Authority | NOT RESEARCHED | Official authority source required |
| Monaco | MC | Jurisdiction | French/EU private-market formats may apply; exact national format unknown | Monaco Tax Administration | NOT RESEARCHED | Official authority source required |
| San Marino | SM | Jurisdiction | Italian/FatturaPA-related exchange and national rules unknown | Inland Revenue Office | NOT RESEARCHED | Official authority source required |
| Vatican City | VA | Jurisdiction | No standalone implementation research evidence | Vatican financial authorities | NOT RESEARCHED | Official authority source required |

**Country/jurisdiction inventory count:** 27 EU + 4 EFTA/EEA states + 20 wider European or geographically European jurisdictions.
