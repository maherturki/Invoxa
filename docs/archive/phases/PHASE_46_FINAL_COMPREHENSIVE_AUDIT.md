# INVOXA Ã¢â‚¬â€ PHASE 46: FINAL COMPREHENSIVE PRODUCT AUDIT

Audit date: 2026-12-12  
Repository: `maherturki/Invoxa`  
Local branch: `main`  
Audit scope: evidence after Phases 1-45

## A. Executive summary

### Overall implementation maturity

INVOXA has moved beyond a parser-only prototype. The repository contains a normalized invoice model, secure XML parsing, format/profile detection, several format adapters, a substantial validation and artifact-governance layer, temporary sessions, Playwright PDF rendering, and a localized Next.js workflow.

The implementation is strongest in:

- deterministic syntax/profile identification and explicit unsupported-profile states;
- generic UBL 2.1, CII D16B, FatturaPA, ebInterface 6.1, e-SLOG 2.0, ISDOC 6.0.2, KSeF FA(3), and Facturae parsing paths;
- decimal-preserving normalized values and unmapped-field retention;
- secure XML parsing defaults that disable DTD loading, entities, and network access;
- artifact provenance/checksum enforcement and licensing gates;
- independent tests for parsing, detection, PDF rendering, sessions, validation, and frontend behavior.

The implementation is not release-complete. Coverage remains concentrated in parsing/detection and partly in validation; numerous country profiles are explicitly identified but not validated. KSeF has XSD validation, while several other national formats do not. PDF/A-3 generation is not implemented, and PDF/A-3 verification is only optional external verification. There are also fixture and artifact licensing limitations that must prevent the product from overstating official validation coverage.

### Major weaknesses

1. **No PDF/A-3 generation**: the API deliberately returns 501 for `pdfa3`.
2. **National-profile validation gaps**: Peppol, Factur-X/ZUGFeRD, XRechnung runtime CIUS/XSD stages, FatturaPA XSD/SDI rules, and several country profiles remain unsupported or blocked.
3. **Many country entries are detection-only or partial**: profile registry presence is not equal to national conformance verification.
4. **Official evidence is incomplete**: several official samples lack upstream digest verification or redistribution clearance.
5. **Privacy boundary depends on temporary storage and process lifecycle**: the session store writes original uploads to disk and only performs 30-minute cleanup through startup and periodic in-process cleanup.
6. **Frontend test/build warnings** are limited to Vite configuration compatibility, but no end-to-end browser run was performed in this audit.

### Readiness

**Verdict: READY FOR STABILIZATION Ã¢â‚¬â€ implementation exists but requires fixes.**

The product is suitable for an internal stabilization cycle, but it is not ready for beta or production release while unsupported validation and PDF/A-3 capabilities are presented alongside detection results or remain undocumented in user-facing workflows.

## B. Country and format coverage matrix

Classification definitions:

1. Fully implemented and verified
2. Implemented but partially verified
3. Detection only
4. Generic syntax support only
5. Planned or missing
6. Unsupported or blocked by licensing/artifact availability

| Country | Format/profile | Syntax/version | Parser | Detection | XSD | EN 16931/National rules | PDF | Classification and evidence |
|---|---|---|---|---|---|---|---|---|
| Cross-border | UBL 2.1 | UBL 2.1 | `ubl.py` | Yes | Generic UBL XSD not runtime-cleared | Generic Schematron not applicable | Tested | 4 Ã¢â‚¬â€ generic syntax; generic UBL XSD is unsupported |
| Cross-border | CII | UN/CEFACT CII D16B | `cii.py` | Yes | CII D16B available | EN 16931 XSLT available | Tested | 2 Ã¢â‚¬â€ parser and generic D16B support; profile-specific completeness depends on fixtures |
| Cross-border | EN 16931 UBL | UBL 2.1 | `ubl.py` | Yes | XSD stage available/varies | EN 16931 XSLT bundled | Tested | 2 Ã¢â‚¬â€ sample-backed; not all XSD gates are accepted as implementation |
| Cross-border | EN 16931 CII | CII D16B | `cii.py` | Yes | CII D16B and EN 16931 stages exist | EN 16931 XSLT bundled | Tested | 2 Ã¢â‚¬â€ parsing and Schematron coverage exist; official conformance remains limited |
| Cross-border | Peppol BIS Billing 3.0 | UBL 2.1 | `ubl.py` | Yes | Generic UBL stage only | Peppol rules/license blocked | Tested | 6 Ã¢â‚¬â€ identified and parsed, but profile/code-list validation is blocked |
| Germany | XRechnung UBL/CII 3.0.2 | UBL/CII | UBL/CII adapters | Yes | Bundled XSD; runtime CIUS/XSD blocked | CEN and KOSIT XSLT/CIUS stages partially blocked | Tested | 6 Ã¢â‚¬â€ exact profile detection and parsing, validation not available for release claims |
| Germany | Factur-X/ZUGFeRD CII | CII D16B | `cii.py` | Yes | No Factur-X/ZUGFeRD XSD path | No profile Schematron | Tested via synthetic CII | 6 Ã¢â‚¬â€ detection/generic parsing only; no official positive conformance fixture |
| Italy | FatturaPA FPR12/FPA12 1.2 | FatturaPA 1.2 | `fatturapa.py` | Yes | No runtime official XSD | Local code lists and fixture mutations; SDI rules not implemented | Tested | 2 Ã¢â‚¬â€ parser strong, national validation incomplete |
| Austria | ebInterface 6.1 | ebInterface XML | `ebinterface.py` | Yes | No bundled national XSD | No national rules | Tested synthetic | 2 Ã¢â‚¬â€ parser/detection only; no official XSD evidence |
| Austria older | ebInterface 6.0 | XML | No parser dispatch | Recognized | No | No | No | 6 Ã¢â‚¬â€ recognized but unsupported |
| Slovenia | e-SLOG 2.0 | UN/EDIFACT-like XML | `eslog.py` | Yes | XSD bundled and tests | Implemented business-rule subset | Tested official/synthetic | 2 Ã¢â‚¬â€ not treated as complete national certification |
| Czech Republic | ISDOC 6.0.2 | ISDOC XML | `isdoc.py` | Yes | XSD and XMLDSIG XSD bundled | Schematron bundled | Synthetic and PDF tests | 2 Ã¢â‚¬â€ synthetic positive/credit-note evidence; signature verification not complete |
| Spain | Facturae 3.2.2 | Facturae XML | `facturae.py` | Yes | No | No | Tested parser | 3 Ã¢â‚¬â€ identification and parser; validation absent |
| Poland | KSeF FA(3) 1-0E | KSeF XML | `ksef.py` | Yes | Bundled 1-0E XSD | KSeF code lists not implemented | Tested | 2 Ã¢â‚¬â€ XSD and official positive fixture; code lists remain `NOT_RUN` |
| Romania | RO_CIUS 1.0.1 | UBL | `ubl.py` | Yes | No | National Schematron absent | Generic UBL/PDF | 3/6 Ã¢â‚¬â€ synthetic identification and parsing only |
| Croatia | HR CIUS/eRaÃ„Âun | UBL | No parser-specific adapter | No | No | No | No | 5/6 Ã¢â‚¬â€ explicitly not supported |
| Greece | Peppol BIS 3.0 | UBL | `ubl.py` | Yes | No | No | Generic UBL/PDF | 3/6 Ã¢â‚¬â€ detection and generic parsing only |
| Latvia | EN 16931/Peppol 3.0 | UBL | `ubl.py` | Yes | No | No | Generic UBL/PDF | 3/6 Ã¢â‚¬â€ partial registry coverage |
| Slovakia | EN 16931/Peppol 3.0 | UBL | `ubl.py` | Yes | No | No | Generic UBL/PDF | 3/6 Ã¢â‚¬â€ partial registry coverage |
| Ireland | Peppol BIS 3.0 | UBL | `ubl.py` | Yes | No | No | Generic UBL/PDF | 3/6 Ã¢â‚¬â€ partial registry coverage |
| Bulgaria | EN 16931/Peppol 3.0 | UBL | `ubl.py` | Yes | No | No | Generic UBL/PDF | 3/6 Ã¢â‚¬â€ partial registry coverage |
| Belgium | Peppol BIS Profile 01 | UBL | `ubl.py` | Yes | Blocked Peppol profile | Synthetic domestic rules/codelists | Generic UBL/PDF | 3/6 Ã¢â‚¬â€ synthetic country rules only |
| Luxembourg | Peppol BIS Profile 01 | UBL | `ubl.py` | Yes | Blocked Peppol profile | Public-procurement context synthetic | Generic UBL/PDF | 3/6 Ã¢â‚¬â€ no national CIUS inferred |
| Netherlands | NLCIUS/SI-UBL 2.0.3.14 + CII 1.0.3.14 | UBL/CII | `ubl.py`/`cii.py` | Yes | UBL/CII XSD gate | Bundled NLCIUS XSLTs | Generic PDF | 2 Ã¢â‚¬â€ official testset-backed identification and Schematron execution, redistribution requires review |
| Denmark | OIOUBL | Ã¢â‚¬â€ | No adapter | No | No | No | No | 5 Ã¢â‚¬â€ planned |
| Norway | EHF | Ã¢â‚¬â€ | No adapter | No | No | No | No | 5 Ã¢â‚¬â€ planned |
| Finland | Finvoice/TEAPPSXML | Ã¢â‚¬â€ | No adapter | No | No | No | No | 5 Ã¢â‚¬â€ planned |
| Sweden | Peppol/Svefaktura | UBL/variant | No profile-specific adapter | No | No | No | No | 5 Ã¢â‚¬â€ planned |
| Portugal | CIUS-PT | UBL | No adapter | No | No | No | No | 5 Ã¢â‚¬â€ planned |
| Estonia, Lithuania, Cyprus, Hungary, Malta | Peppol BIS 3.0 | UBL | No separate adapter | Generic UBL registry only | No | No | Generic UBL/PDF | 5 Ã¢â‚¬â€ planned/missing |

### Duplicates and conflicts

- Generic UBL and EN 16931/Peppol entries share the UBL parser and may differ only by profile identifiers.
- XRechnung UBL and CII share the same specification but use separate syntax adapters and XSLT paths.
- Factur-X and ZUGFeRD share CII syntax and profile-specific identifiers, but the registry intentionally collapses them into `Factur-X/ZUGFeRD CII`.
- NLCIUS UBL and CII have separate XSLT paths and should remain semantically distinct.
- Croatia is registered as not supported; Croatian PDF presentation labels exist in the PDF renderer even though no parser/profile implementation exists. This is presentation localization, not format support.

## C. Architecture and integration assessment

- Backend: FastAPI, Pydantic, lxml, SAXONCHE, Playwright.
- Frontend: Next.js 16 App Router, next-intl, React, Vitest.
- The frontend calls `/api/conversions`, session retrieval, validation, PDF generation, and delete endpoints.
- Parsing is separate from validation and is not cancelled when a validation stage is unsupported.
- Detection and profile resolution produce separate fields for syntax, profile, country, specification, validation level, and capability.
- Session state is in memory and linked to an isolated temp directory; there is no database.
- PDF rendering uses a Jinja2-controlled template and Chromium.

No critical broken backend/frontend endpoint mismatch was found. The API contract and frontend types cover unsupported status and PDF endpoints.

Potential architecture issues:

1. The session directory is on local disk and stores `original.bin` even after normalized parsing.
2. Cleanup is in-process. Restart is the first orphan scan, and periodic cleanup every 300 seconds only runs in the application lifespan.
3. Multiple application workers do not share session state or session directories unless externally coordinated.
4. Browser lifecycle is reusable and isolated in Chromium contexts, but a browser crash recovery path should be treated as a reliability concern.

## D. Parsing and semantic integrity findings

Verified strengths:

- Decimal values are used for monetary fields.
- CII, UBL, FatturaPA, KSeF, and other adapters retain source precision in tested cases.
- FatturaPA unknown fields and CII/ebInterface extras are retained as unmapped fields.
- UBL/CII document type codes and credit-note roots are distinguished.
- Multiple VAT breakdowns, adjustments, payments, preceding references, attachments, and withholding concepts exist in the normalized model.
- Unsupported fields are represented instead of silently translated or altered in supported parser tests.

Limits and risks:

- Invoice parsing success is independent of validation success in normal code flow.
- Optional fields not found remain `None` or empty collections.
- Unsupported or unknown document types are represented as `unknown`/`other` rather than being silently converted.
- The audit did not verify all parser branches for every possible official country fixture.
- Unknown source fields cannot be guaranteed preserved for parsers that do not explicitly add unmapped fields.
- Source text, identifiers, and descriptions are not translated by the PDF renderer.
- A semantic-equivalence test suite covering totals across every format was not established.

## E. Validation completeness findings

Validation layers exist with explicit status separation:

- XML well-formedness: implemented.
- XSD: generic UBL and CII stages and pinned national XSD stages where present.
- EN 16931: bundled XSLT is available for UBL/CII.
- National/CIUS: partial for XRechnung, NLCIUS/SI-UBL, e-SLOG, ISDOC, RO_CIUS gates, and Belgium/Luxembourg synthetic rules.
- Code-list: partial FatturaPA/e-SLOG/ISDOC and availability gates.
- Signature presence/verification: partial presence/XSD support; not full cryptographic validation.
- PDF/A-3: verification-only external support; not generation.

Important limits:

- Peppol XSD/Schematron/license gates remain blocked.
- XRechnung runtime XSD/CIUS stages remain blocked.
- FatturaPA XSD and complete SDI/SdI business rules are not implemented.
- KSeF code-list validation is `NOT_RUN`.
- The NLCIUS fixtures and NLCIUS/SI-UBL artifact redistribution terms require review.
- Generic XSD passing must not be described as legal or national compliance.
- Validation ordering and explicit unsupported states are implemented, but unsupported capability is still exposed as a valid parsing result.

## F. PDF rendering assessment

The ordinary PDF pipeline is:

`normalized invoice model -> Jinja2 HTML -> CSS -> Chromium/Playwright -> ordinary PDF`.

Verified behavior:

- Chromium is reused and contexts are isolated.
- Rendering has configured concurrency and timeout controls.
- Playwright is not used for external document-processing APIs.
- Jinja2 autoescape is enabled.
- PDF labels are localized for static presentation.
- Ordinary PDF tests pass.
- PDF/A-3 generation and embedding are not implemented.

Limits:

- PDF/A-3 hybrid handling must remain identification/verification only.
- The route explicitly rejects `pdfa3` with 501.
- Optional VeraPDF verification reports compliance or unsupported/failed status, but no real VeraPDF executable was configured or invoked in this audit.
- No visual browser screenshot or accessibility review was performed.
- No real long-page, overflow, or multi-page end-to-end visual fixture was measured.

## G. Frontend and localization assessment

The frontend implements the complete API-backed state flow: upload, conversion, detection, parsing/validation display, invoice preview, PDF language selection, preview/download, unsupported response handling, and session cleanup on reset/unmount.

Verified:

- 22 frontend tests pass across 4 test files.
- Frontend lint passes.
- Production build passes.
- Frontend covers English, French, German, Italian, and Dutch routes/locales.
- Static labels are localized; PDF labels also support English, French, German, Italian, Dutch, and code has Romanian/Croatian presentation labels.
- Unsupported and malformed documents receive explicit user-facing states.

Potential issues:

- The progress UI advances simulated progress independently of backend progress.
- PDF/A-3 is not exposed as a viable ordinary output.
- Frontend test coverage is unit/component coverage, not a real browser end-to-end workflow.
- There was no external network/browser visual run in this audit.

## H. Security and privacy assessment

Verified protections:

- XML parsing uses `resolve_entities=False`, `no_network=True`, `load_dtd=False`, `huge_tree=False`, and `recover=False`.
- Upload suffix and content/signature checks are enforced.
- Maximum upload size is configured at 25 MB by default.
- Session IDs use `uuid.uuid4().hex`.
- Session data is separated into per-session directories.
- CORS, cache-control, and no-store headers are implemented.
- Jinja2 HTML autoescape is enabled.
- Chromium rendering is local and does not call an external document-processing API.
- Artifact paths and fixture paths are constrained against traversal.

Residual risks:

- Original invoice bytes are written as `original.bin` and remain on disk for the TTL.
- Temporary cleanup is not guaranteed across process crashes until startup cleanup recognizes expired directories.
- Periodic cleanup every 300 seconds is process-internal and may not be reliable in a crash or multi-worker deployment.
- HTTPS termination is deployment responsibility.
- No application-level database/authentication/privacy-compliance evidence was introduced by this audit.
- No invoice content was observed in test console logs.
- PDF rendering external-resource loading was not end-to-end tested.

No claim of GDPR certification or legal compliance is supported.

## I. Performance and reliability assessment

Verified:

- Chromium is reused through the application lifecycle.
- A browser lifecycle lock and concurrency semaphore exist.
- Configurable PDF timeout exists.
- 258 backend tests collect and pass.
- 22 frontend tests pass.
- Frontend lint/build pass.

Not measured:

- p95 upload/parse time;
- maximum large-file parsing memory;
- concurrent PDF rendering throughput;
- browser restart recovery under load;
- cleanup behavior after an abrupt process kill;
- exact browser output for Unicode and multi-page layouts.

No external load or production traffic was run.

## J. Test coverage assessment

| Suite | Result |
|---|---|
| Backend pytest | 258 tests collected and passed |
| Frontend Vitest | 4 files passed, 22 tests passed |
| Frontend ESLint | Passed |
| Frontend Next.js production build | Passed |
| Backend lint/format | Not rerun because no task-specific baseline command was requested; existing suite passed |

Test strengths:

- 41 fixture records are governed by a fixture manifest, with official/synthetic/derivative classifications.
- Positive and negative parser/detection/validation tests exist.
- XML entity protection, session cleanup, PDF rendering, and PDF/A-3 verifier behavior are explicitly tested.
- FatturaPA, CII, UBL, ebInterface, ISDOC, e-SLOG, XRechnung detection, and KSeF paths have targeted tests.

Coverage gaps:

- No complete browser end-to-end test executed.
- No real PDF visual/layout measurements.
- No real VeraPDF conformance run.
- Many country profiles have synthetic or no fixtures.
- Official negative conformance fixtures are missing for several formats.
- KSeF code-list rules are not implemented.
- National XSD coverage remains incomplete.
- No performance benchmark or load test was run.

## K. Documentation and product-claim assessment

The repository documentation is generally more cautious than a marketing surface and distinguishes:

- parsing from conformance;
- identified profiles from supported validation;
- ordinary PDF from PDF/A-3;
- synthetic fixtures from official evidence;
- fixture redistribution concerns from upstream license evidence.

Remaining claim risks:

- "Fully supports" or "implemented" terminology must be read alongside capability status.
- README and support matrices may be interpreted as format support when only detection/parsing is implemented.
- PDF/A-3 documentation must remain explicit that no generation exists.
- Privacy text must remain an architecture description, not a claim of GDPR compliance.
- National validation must never be described as legal certification.

## L. Prioritized issue register

### P46-001

- **Severity:** High
- **Affected component:** PDF generation
- **Exact locations:** [conversions.py](../../../backend/app/api/routes/conversions.py#L291), [pdf_generator.py](../../../backend/app/rendering/pdf_generator.py)
- **Reproduction:** POST `/api/conversions/{session}/pdf` with `{"output_format":"pdfa3",...}`.
- **Expected:** A PDF/A-3 conformant PDF with embedded source XML, if the release claims PDF/A-3.
- **Actual:** HTTP 501; ordinary readable PDF only.
- **Evidence:** Route explicitly rejects PDF/A-3; PDF generator is Chromium ordinary PDF.
- **Recommended resolution:** Implement and independently verify PDF/A-3 only in a dedicated stabilization package, or keep it prominently marked unsupported.

### P46-002

- **Severity:** High
- **Affected component:** Country validation
- **Exact locations:** [service.py](../../../backend/app/validation/service.py#L1590), [registry.py](../../../backend/app/profiles/registry.py)
- **Reproduction:** Upload Peppol/XRechnung/Factur-X/NLCIUS/FatturaPA variants and compare `profile_status` and `*_status`.
- **Expected:** Only advertised national stages execute with supported status.
- **Actual:** Many profiles remain identified/parsed while national XSD/Schematron/code-list stages are unsupported or blocked.
- **Evidence:** Explicit unsupported/block statuses and partial registry entries.
- **Recommended resolution:** Stabilize profile capability reporting and prioritize the release-critical profiles.

### P46-003

- **Severity:** High
- **Affected component:** FatturaPA validation
- **Exact locations:** [service.py](../../../backend/app/validation/service.py#L1590), [service.py](../../../backend/app/validation/service.py#L1621)
- **Reproduction:** Upload FatturaPA with invalid transmission codes or format-specific business-rule violations.
- **Expected:** Official XSD and national/SDI business-rule validation according to the documented release.
- **Actual:** Code-list checks execute; XSD/national complete validation is unsupported.
- **Evidence:** Explicit status code and block reason in validation service.
- **Recommended resolution:** Remove broad FatturaPA compliance claims or complete XSD and authority rules.

### P46-004

- **Severity:** High
- **Affected component:** KSeF validation
- **Exact locations:** [service.py](../../../backend/app/validation/service.py#L2050), [artifacts.py](../../../backend/app/validation/artifacts.py)
- **Reproduction:** Submit an FA(3) invoice with an invalid code not covered by XSD enumerations.
- **Expected:** XSD plus code-list validation.
- **Actual:** XSD executes; code-list validation is `NOT_RUN`.
- **Evidence:** Explicit code-list implementation gap.
- **Recommended resolution:** Implement a pinned and tested KSeF code-list stage or keep the profile partially verified.

### P46-005

- **Severity:** Medium
- **Affected component:** Temporary storage/privacy
- **Exact locations:** [sessions.py](../../../backend/app/storage/sessions.py#L64), [sessions.py](../../../backend/app/storage/sessions.py#L87), [main.py](../../../backend/app/main.py)
- **Reproduction:** Create a session, inspect temp storage, crash the process, and restart after TTL.
- **Expected:** Invoice bytes are removed promptly on success, failure, or crash.
- **Actual:** Raw bytes remain in `original.bin` for session TTL; cleanup relies on startup and process-local periodic cleanup.
- **Evidence:** Session store writes raw upload bytes and only periodic cleanup invokes expiry.
- **Recommended resolution:** Add guaranteed transactional cleanup, stronger crash recovery, and storage-at-rest controls; document TTL accurately.

### P46-006

- **Severity:** Medium
- **Affected component:** Deployment reliability
- **Exact locations:** [main.py](../../../backend/app/main.py), [sessions.py](../../../backend/app/storage/sessions.py)
- **Reproduction:** Run more than one backend worker and submit/delete conversions.
- **Expected:** Session routing works across all workers.
- **Actual:** Session state is process-local and in-memory.
- **Evidence:** README also warns session routing/isolation must be configured for multiple workers.
- **Recommended resolution:** Restrict production to one worker, or implement shared routing/storage with isolated directories.

### P46-007

- **Severity:** Medium
- **Affected component:** Hybrid PDF handling
- **Exact locations:** [detector.py](../../../backend/app/detection/detector.py#L447), [conversions.py](../../../backend/app/api/routes/conversions.py)
- **Reproduction:** Upload ambiguous/multiple embedded XML attachments or missing PDF/A-3 metadata.
- **Expected:** Ambiguous or metadata-invalid hybrid PDFs are rejected or clearly unsupported.
- **Actual:** Detection returns explicit ambiguity/reasons, and PDF/A-3 conformance remains unverified.
- **Evidence:** Explicit attachment collection and ambiguity branches.
- **Recommended resolution:** Keep hybrid support at a clearly identified preview/detection stage until PDF/A-3 and source/PDF binding are independently verified.

### P46-008

- **Severity:** Medium
- **Affected component:** Fixture evidence
- **Exact locations:** [fixture_governance.py](../../../backend/tests/unit/test_fixture_governance.py), [FIXTURE_COVERAGE_MATRIX.md](../../validation/FIXTURE_COVERAGE_MATRIX.md)
- **Reproduction:** Classify official fixture evidence and compare upstream digest fields.
- **Expected:** Untouched official evidence has verified publisher and upstream checksum.
- **Actual:** EN 16931/FatturaPA upstream digests are unknown, and FatturaPA/NLCIUS/Peppol redistribution terms require review.
- **Evidence:** Fixture matrix explicitly documents these limitations.
- **Recommended resolution:** Complete source verification and licensing clearance before beta claims that imply official conformance.

### P46-009

- **Severity:** Medium
- **Affected component:** e-SLOG/ISDOC/FatturaPA evidence
- **Exact locations:** [FIXTURE_COVERAGE_MATRIX.md](../../validation/FIXTURE_COVERAGE_MATRIX.md), [test_format_parsers.py](../../../backend/tests/unit/test_format_parsers.py)
- **Reproduction:** Compare positive test fixtures to official authority samples.
- **Expected:** Positive national conformance evidence should come from official conformance suites.
- **Actual:** Several national formats have synthetic positive or identification fixtures.
- **Evidence:** Fixture matrix classifications.
- **Recommended resolution:** Add official fixtures and positive/negative authority regression cases where licensing permits.

### P46-010

- **Severity:** Low
- **Affected component:** Frontend end-to-end verification
- **Exact locations:** [ConversionWorkspace.tsx](../../../frontend/src/features/conversion/ConversionWorkspace.tsx), [FileUpload.tsx](../../../frontend/src/components/upload/FileUpload.tsx)
- **Reproduction:** Run upload, validation, preview, PDF download, unsupported format, and reset flows in a real browser.
- **Expected:** All API states and downloads work in the real browser.
- **Actual:** Only unit/component tests were run; no browser E2E or visual layout run was performed.
- **Evidence:** Vitest passed 22 tests; no Playwright browser test suite was run.
- **Recommended resolution:** Add a small Playwright end-to-end suite for release-critical workflow and responsive layouts.

## M. Phase 47 stabilization plan

### Work package 1 Ã¢â‚¬â€ Capability truth and release claims

- Consolidate format/profile capability states.
- Remove or fence beta claims for unimplemented national validation.
- Ensure UI labels distinguish syntax detection, parsing, XSD, Schematron, country rules, and compliance certification.
- Add a centralized supported/release-blocked capability matrix.

### Work package 2 Ã¢â‚¬â€ PDF/A-3 and hybrid PDF decision

- Decide whether PDF/A-3 is a beta requirement.
- If required, implement PDF/A-3 generation, embedded XML, PDF/A metadata, and independent VeraPDF verification.
- If not required, keep ordinary PDF and hybrid detection as explicitly separate capabilities and remove any ambiguous user-facing messaging.

### Work package 3 Ã¢â‚¬â€ Validation coverage completion

- Complete FatturaPA XSD/authority validation path or remain partial.
- Implement KSeF code-list validation.
- Complete release-critical XRechnung and Peppol gates where legal-artifact licensing permits.
- Expand positive/negative official conformance fixture sets.

### Work package 4 Ã¢â‚¬â€ Privacy and session lifecycle

- Verify and harden TTL cleanup on success and failure.
- Add crash/orphan cleanup that is reliable across restarts and workers.
- Add storage-at-rest and retention configuration documentation.
- Decide whether raw upload bytes need to be stored at all.

### Work package 5 Ã¢â‚¬â€ Reliability and end-to-end verification

- Define worker deployment limits or implement shared session routing.
- Add real browser E2E tests for all supported workflow states.
- Add PDF visual/multipage/Unicode checks.
- Add a small performance smoke test for maximum-size uploads and concurrent PDF generation.

## N. Phase 48 release-readiness checklist

All items below are required before beta or release:

- [ ] No Critical or High issue remains unresolved.
- [ ] PDF product claims match actual implementation: ordinary PDF, PDF/A-3, or neither.
- [ ] PDF/A-3 uses independent VeraPDF verification if PDF/A-3 is claimed.
- [ ] XSD, Schematron, country rules, code lists, and parser stages are all clearly distinguished.
- [ ] FatturaPA official validation and KSeF code lists are complete or explicitly marked unsupported.
- [ ] Peppol, XRechnung, Factur-X/ZUGFeRD, and national profile capabilities are not overstated.
- [ ] Official fixtures used as evidence have source and checksum provenance sufficient for the release.
- [ ] Redistribution and license restrictions are cleared for all shipped validation artifacts and fixtures.
- [ ] Crash and success/failure cleanup are verified.
- [ ] Raw upload retention and temporary-directory TTL are documented and operational.
- [ ] HTTPS termination, CORS, upload limits, and production proxy behavior are documented and tested.
- [ ] One-worker or shared-session architecture is selected and tested.
- [ ] Frontend E2E tests cover upload, detection, parsing, validation, PDF preview, download, unsupported format, and reset.
- [ ] PDF visual checks cover multiple pages, repeated headers, overflow, Unicode, and missing fields.
- [ ] Production build, lint, backend suite, and frontend suite pass in the release environment.
- [ ] README/support matrices contain no unsupported compliance or PDF/A-3 claims.
- [ ] Privacy/security text explicitly excludes GDPR certification or legal certification claims.

## O. Final verdict

**READY FOR STABILIZATION Ã¢â‚¬â€ implementation exists but requires fixes.**

The verdict is supported by passing backend/frontend suites and a credible implementation, but also by incomplete national validation, explicit PDF/A-3 non-generation, unresolved artifact/fixture licensing questions for some formats, and process-local temporary-session reliability. These issues are genuine stabilization work, not cosmetic improvements.
