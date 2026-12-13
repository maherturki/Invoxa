# INVOXA Complete European Coverage and Release Report

**Report date:** 2026-12-13  
**Repository:** maherturki/Invoxa  
**Branch:** main

## Executive verdict

**RELEASE READY WITH DOCUMENTED LIMITATIONS**

The implemented detection, parsing, normalization, ordinary-PDF rendering, session,
security, PDF/A-3 attachment, and validation-status workflows are regression-tested.
The release must not be described as complete national e-invoice conformance.
Official or redistributable profile-rule packages that remain unavailable are
reported as unsupported, not passed.

## A. Country-by-country matrix

| Country | Format | Profile | Version | Detection | Parsing | Validation | PDF Rendering | E2E Tests | Remaining Gaps |
|---|---|---|---|---|---|---|---|---|---|
| Austria | ebInterface | ebInterface 6.1 | 6.1 | Tested | Tested | UNSUPPORTED national rules | Tested | Backend and PDF matrix | Official XSD, Schematron and signature verification |
| Belgium | Peppol BIS Billing / EN 16931 | Peppol 3.0 / UBL | 3.0 | Tested | Tested | Selected domestic VAT checks + explicit Peppol gates | Tested | Backend | Full Peppol package and Belgian authority profile |
| Bulgaria | EN 16931 / Peppol | Shared EN 16931 / Peppol | 3.0 | Tested | Generic UBL/CII reuse | Explicit no-national-CIUS gate | Generic PDF reuse | Backend | Bulgarian national package |
| Croatia | HR-CIUS/eRačun | HR CIUS | Unpinned | NOT_SUPPORTED exact profile | Generic syntax only | UNSUPPORTED | Generic PDF only | Backend limitation tests | KPD code list, official XSD/Schematron, Fiscalization 2.0 |
| Cyprus | EN 16931 / Peppol | Shared Peppol profile | 3.0 | Tested party-country resolution | Generic UBL reuse | UNSUPPORTED profile rules | Generic PDF reuse | Backend | Exact Cypriot release/package |
| Czech Republic | ISDOC | ISDOC 6.0.2 | 6.0.2 | Tested | Tested | XSD + selected Schematron subset | Tested | Backend and PDF matrix | Full XSLT 2.0 compilation and signatures |
| Denmark | OIOUBL | OIOUBL | Unpinned | NOT_SUPPORTED exact profile | NOT_SUPPORTED national adapter | UNSUPPORTED | NOT_SUPPORTED national PDF adapter | None | Exact package, fixture and license |
| Estonia | EN 16931 / Peppol | Shared Peppol profile | 3.0 | Tested party-country resolution | Generic UBL reuse | UNSUPPORTED profile rules | Generic PDF reuse | Backend | Estonian national release/package |
| Finland | Finvoice / TEAPPSXML | National formats | Unpinned | NOT_SUPPORTED exact profile | NOT_SUPPORTED | UNSUPPORTED | NOT_SUPPORTED | None | Official pinned artifacts and fixtures |
| France | Factur-X | Factur-X / ZUGFeRD CII | Profiles 1.0 | Tested | Generic CII + hybrid extraction | Profile stages blocked/explicit | Hybrid and ordinary PDF | Backend and PDF matrix | Profile XSD/Schematron and profile conformance |
| Germany | XRechnung | XRechnung CII/UBL | 3.0 | Tested | Tested | KOSIT stages availability-gated | Tested | Backend | CII CVD/unsupported variants |
| Germany | Factur-X/ZUGFeRD | CII hybrid profiles | 1.0/2.6 | Tested | Generic CII | UNSUPPORTED profile validation | Tested ordinary/hybrid PDF | Backend | Profile conformance |
| Greece | Peppol BIS Billing | Peppol 3.0 | 3.0 | Tested | Tested generic UBL | Country scope + blocked full Peppol package | Tested | Backend | Full Peppol official package |
| Hungary | EN 16931 / Peppol | Shared Peppol profile | 3.0 | Tested party-country resolution | Generic UBL reuse | UNSUPPORTED profile rules | Generic PDF reuse | Backend | Hungarian national release/package |
| Ireland | Peppol BIS Billing | Peppol 3.0 | 3.0 | Tested | Tested generic UBL | Exact public-sector scope only | Tested | Backend | Full Peppol package |
| Italy | FatturaPA | FPR12/FPA12 | 1.2.3 | Tested | Tested | Opt-in official XSD; national rules gated | Tested | Backend and PDF matrix | Complete SdI rule package |
| Latvia | EN 16931 / Peppol | Shared EN 16931 / Peppol | 3.0 | Tested | Generic UBL/CII reuse | No separate Latvian CIUS | Generic PDF reuse | Backend | Latvian CIUS package |
| Lithuania | EN 16931 / Peppol | Shared Peppol profile | 3.0 | Tested party-country resolution | Generic UBL reuse | UNSUPPORTED profile rules | Generic PDF reuse | Backend | Lithuanian national release/package |
| Luxembourg | EN 16931 / Peppol | Shared Peppol profile | 3.0 | Tested party-country resolution | Generic UBL reuse | Contextual public-procurement scope | Generic PDF reuse | Backend | Luxembourg-specific CIUS/rules |
| Malta | EN 16931 / Peppol | Shared Peppol profile | 3.0 | Tested party-country resolution | Generic UBL reuse | UNSUPPORTED profile rules | Generic PDF reuse | Backend | Maltese national release/package |
| Netherlands | NLCIUS/SI-UBL | SI-UBL 2.0/NLCIUS | 2.0.3.14 | Tested | Tested | Selected official Schematron; license-gated | Generic PDF reuse | Backend | Full license-cleared package |
| Netherlands | NLCIUS-CII | NLCIUS-CII | 1.0.3.14 | Tested | Tested | Selected official Schematron; license-gated | Generic PDF reuse | Backend | Full license-cleared package |
| Poland | KSeF FA(3) | FA(3) | 1-0E | Tested | Tested | Official XSD and code-list subset | Tested | Backend and PDF matrix | Submission, acceptance and full code lists |
| Portugal | CIUS-PT | CIUS-PT | Unpinned | NOT_SUPPORTED exact profile | NOT_SUPPORTED national adapter | UNSUPPORTED | NOT_SUPPORTED | None | Exact official release and fixture |
| Romania | RO_CIUS | CIUS-RO | 1.0.1 | Tested | Generic UBL | UNSUPPORTED official package | Generic PDF reuse | Backend | Exact redistributable XSD/Schematron |
| Slovakia | EN 16931 / Peppol | Shared EN 16931 / Peppol | 3.0 | Tested | Generic UBL/CII reuse | No separate Slovak CIUS | Generic PDF reuse | Backend | 2027 national implementation artifacts |
| Slovenia | e-SLOG | e-SLOG 2.0 | 2.0 | Tested | Tested | Official XSD + selected business/code rules | Tested | Backend and PDF matrix | Official Schematron/signatures |
| Spain | Facturae | Facturae | 3.2.2 | Tested | Tested | UNSUPPORTED XSD/business/signatures | Tested | Backend and PDF matrix | Official runtime package and signatures |
| Sweden | Svefaktura / Peppol | Legacy Svefaktura / Peppol | Unpinned | Legacy exact profile unsupported | NOT_SUPPORTED legacy; Peppol generic reuse | UNSUPPORTED national package | Generic Peppol PDF only | Backend where generic | Legacy and current authority package |

Additional European scope represented in party-country resolution:
Norway, Switzerland, Iceland, Liechtenstein, United Kingdom, Turkey, Serbia,
North Macedonia, Bosnia and Herzegovina, Montenegro, Albania, Kosovo, Moldova,
Ukraine, Georgia, Armenia and Azerbaijan. These countries are not each claimed
as a separately implemented national invoice-profile conformance package.

## B. Format/profile matrix

| Format/Profile | Detection | Parsing | Validation | PDF |
|---|---|---|---|---|
| Generic UBL 2.x | Implemented | Implemented | Selected generic XSD/Schematron stages | Implemented |
| Generic UN/CEFACT CII D16B | Implemented | Implemented | D16B/EN stages available where artifacts execute | Implemented |
| EN 16931 UBL/CII | Implemented | Implemented | Selected official stages; not full national conformance | Implemented |
| Peppol BIS Billing 3.x | Exact/ambiguity-aware detection | UBL parser | Blocked official package, explicitly unsupported | Implemented |
| XRechnung UBL/CII | Implemented | Implemented | KOSIT/CIUS availability-gated | Implemented |
| Factur-X/ZUGFeRD CII | Implemented + PDF attachment extraction | Generic CII | Profile validation unsupported | Implemented ordinary PDF |
| FatturaPA | Implemented | Implemented | Opt-in XSD + code list subset | Implemented |
| ebInterface 6.1 | Implemented | Implemented | UNSUPPORTED | Implemented |
| e-SLOG 2.0 | Implemented | Implemented | XSD/business/code subset | Implemented |
| ISDOC 6.0.2 | Implemented | Implemented | XSD + selected Schematron | Implemented |
| Facturae 3.2.2 | Implemented | Implemented | UNSUPPORTED | Implemented |
| KSeF FA(3) 1-0E | Implemented | Implemented | XSD/code subset | Implemented |
| NLCIUS/SI-UBL | Implemented exact IDs | Implemented via UBL/CII | License-gated official selected rules | Implemented |
| RO_CIUS | Implemented exact and prefix variants | Generic UBL | UNSUPPORTED national package | Generic PDF |
| OIOUBL/EHF/Finvoice/TEAPPSXML/Svefaktura/CIUS-PT/HR-CIUS exact profiles | Registry and limitations exposed; exact adapter unavailable | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED national PDF adapter |

## C. Validation evidence

- EN 16931 UBL/CII official fixture and Schematron/XSD paths execute where the
  pinned artifacts are available.
- The NLCIUS/SI-UBL and XRechnung artifacts are pinned in the repository artifact
  governance manifest with provenance and SHA-256 checks.
- FatturaPA uses an opt-in official XSD path with SHA-256 verification and an
  independent code-list/business subset.
- KSeF uses its pinned 1-0E XSD and code-list-independent checks.
- ISDOC executes a selected implemented Schematron subset; unsupported XSLT 2.0
  compilation is explicitly reported rather than simulated.
- Peppol, Factur-X/ZUGFeRD, Spain, Austria, Croatia, Denmark, Norway, Finland,
  Sweden and Portugal national profile stages remain explicit unsupported stages
  unless a locally available official package is installed and pinned.
- The repository `fixture_manifest.json` is the fixture provenance source.

## D. PDF rendering evidence

The PDF suite covers UBL, CII, FatturaPA, KSeF, e-SLOG, ISDOC, Facturae,
credit notes, Unicode, 80-line multi-page output, payment fields, withholding,
unmapped fields and PDF/A-3 fixture verification. Ordinary PDF output is generated
independently of validation status. PDF/A-3 XML attachment verification is
separate from profile conformance.

## E. Unsupported and blocked capabilities

- Complete Peppol BIS, XRechnung CII CVD/unsupported variant, Factur-X/ZUGFeRD
  profile conformance, and all restricted national packages are not falsely
  presented as passed.
- Exact OIOUBL, EHF, Finvoice, TEAPPSXML, Svefaktura, CIUS-PT and HR-CIUS
  adapters are unsupported until exact profile IDs, official artifacts,
  redistributable fixtures and pinned releases exist.
- Digital-signature verification is unsupported or partial across the national
  formats that require it.

## F. Full regression results

- Backend full pytest suite: passed.
- Backend Ruff: passed.
- Frontend Vitest: 24 tests passed.
- Frontend ESLint: passed.
- Frontend production build: passed.
- Backend targeted profile/parser/validation suite: passed.
- PDF/A-3 and hybrid matrix evidence remains in
  `backend/tests/artifacts/verapdf/` and is not treated as national-profile
  conformance.

## G. Git evidence

New implementation commit:

- `e012a6c` — `docs(release): publish complete European coverage evidence`
- Author: Maher Turki <maherturki25@gmail.com>
- Committer: Maher Turki <maherturki25@gmail.com>
- `070498c` — `feat(european): expand profile registry and EU country resolution`
- Author: Maher Turki <maherturki25@gmail.com>
- Committer: Maher Turki <maherturki25@gmail.com>

Prior work remained intact. No branch switch, push, deployment, reset, rebase,
remote change or commit amendment occurred.

## H. Release verdict

**RELEASE READY WITH DOCUMENTED LIMITATIONS**

This verdict covers ordinary electronic-invoice detection, parsing, normalized
rendering, PDF preview/download, explicit stage reporting and the tested profiles.
It does not certify complete European national compliance. Certification or
authority acceptance must require additional official package, signature, fixture
and independent-validator evidence.
