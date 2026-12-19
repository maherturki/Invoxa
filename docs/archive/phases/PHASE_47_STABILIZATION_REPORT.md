# INVOXA - Phase 47 Stabilization Report

## A. Executive summary

Phase 47 stabilized capability reporting, temporary session handling, validation status accuracy, progress messaging, and browser verification.

Work completed:
- Added a distinct `validation_unsupported` conversion outcome.
- Removed simulated frontend percentage progress.
- Removed original upload bytes and `original.bin` retention from session directories.
- Improved idempotent session and orphan cleanup behavior.
- Hardened KSeF FA(3) code-list status reporting so unavailable code-list data is unsupported rather than passed.
- Added a Playwright browser workflow for upload, parsing, validation, PDF generation, preview, and download controls.
- Updated Vitest discovery to isolate unit tests from Playwright specs.

Work deliberately deferred:
- PDF/A-3 generation remains unsupported.
- Complete FatturaPA SdI rules, Peppol runtime validation, XRechnung runtime CIUS/XSD stages, and national profile certification remain outside verified artifact availability.
- Multi-worker session routing remains unsupported in favor of the existing one-worker deployment model.

Remaining risks:
- Several profiles remain partially implemented or detection-only.
- VeraPDF PDF/A-3 verification remains externally configured and optional.
- Backend Ruff has two existing import-order findings in untouched format adapter files.

## B. Capability accuracy

Backend changes:
- Conversion outcomes now distinguish unsupported validation from successful or warning-only validation.
- Parsing success remains independent of validation stage status.
- KSeF code-list checks return `UNSUPPORTED` when official runtime enum data is unavailable and `NOT_RUN` when no applicable code-list field is found.

Frontend changes:
- Removed simulated interval and percentage-based processing progress.
- The UI now uses indeterminate processing states.
- Parsing status is displayed separately from validation status and no longer uses a green success badge for parsing alone.
- Ordinary PDF output is explicitly identified as not PDF/A-3.

Before/after behavior:
- Before: generic parsing could be presented with warning-like success status despite unsupported validation.
- After: unsupported validation has the distinct `validation_unsupported` outcome while stage-specific validation data remains visible.

Supported and unsupported status examples:
- Parsed generic UBL with no conformance claim: parsing succeeded; validation stages remain stage-specific.
- Peppol/XRechnung or missing official artifacts: `UNSUPPORTED` or blocked with a reason.
- Unexecuted stages: `NOT_RUN`, never `PASSED`.

## C. Privacy and session lifecycle

Original upload retention decision:
- Original invoice bytes are no longer copied to disk or retained in session objects.
- They are not required after parsing and normalized/PDF session data is sufficient for active workflows.

Cleanup behavior:
- Session deletion removes the session directory.
- Expired sessions remove their registry entry and directory.
- Multiple cleanup attempts are idempotent and tolerate missing directories.
- Startup construction scans for stale orphan directories.
- Periodic cleanup removes expired sessions and orphan directories.

Crash recovery:
- The session TTL remains the crash-recovery boundary. Expired directories are removed during startup and periodic cleanup.
- Active session directories are preserved by creation/mtime and TTL until expiry.

Worker deployment model:
- Option A: one backend process and one Uvicorn worker.
- Docker and deployment documentation already use this model; it is documented in `docs/architecture/DEPLOYMENT_ARCHITECTURE.md`.

Security regression results:
- Session isolation tests pass.
- Original upload files are absent after session creation.
- Expired-session cleanup tests pass.
- Existing XML secure-parser protections remain unchanged.
- Orphan cleanup and unrelated-file preservation test pass.

## D. Validation reliability

KSeF FA(3):
- XSD remains implemented.
- Deterministic code-list checks are improved with official enum extraction and explicit unsupported/not-run behavior.
- Audit still requires official provenance/licensing review before broader claims.

FatturaPA:
- Parsing remains supported.
- Complete SdI business-rule and official runtime XSD validation remain incomplete and are not claimed.

Peppol/XRechnung:
- Existing license/artifact gates remain enforced.
- Missing or blocked runtime artifacts remain explicit unsupported stages.

Factur-X/ZUGFeRD:
- Identification and generic CII parsing remain preserved.
- Profile-specific validation is not claimed.

Artifact licensing and provenance:
- No restricted fixture or artifact was redistributed.
- Existing manifest and license gates remain unchanged.

Explicitly unsupported stages:
- National/profile stages, official code-list stages, and PDF/A-3 generation remain explicit where no verified runtime support exists.

## E. E2E and PDF testing

Browser workflow:
- Playwright Chromium workflow passes locally.
- Verified: open app, choose controlled XML fixture, convert, display processing stages, display validation, generate ordinary PDF, show PDF preview, and expose download control.

PDF visual checks:
- Existing backend PDF rendering tests cover ordinary PDF output and PDF/A-3 rejection behavior.
- Full representative visual matrix remains a remaining audit item rather than a claimed validation result.

Localization checks:
- Existing frontend and PDF localization tests continue to pass.
- Five frontend locales and PDF static-label support remain unchanged.

Progress UI:
- Simulated interval progress was removed.
- The UI now shows honest indeterminate loading and completion/failure states.

## F. Full regression results

Exact commands and results:
- `cd /d D:\Invoxa\backend && python -m pytest`
  - 258 passed.
- Targeted backend: `python -m pytest tests/unit/test_sessions.py tests/unit/test_conversion.py tests/unit/test_validation.py`
  - 86 passed.
- `cd /d D:\Invoxa\frontend && npm.cmd test -- --run`
  - 4 files passed, 22 tests passed.
- `npm.cmd run lint`
  - Passed.
- `npm.cmd run build`
  - Passed; all expected routes generated.
- `npm.cmd run test:e2e`
  - 1 Playwright Chromium test passed.
- `python -m ruff check app tests`
  - Two pre-existing import-order findings in `app/formats/facturae.py` and `app/formats/ksef.py`; no Phase 47 modified-file lint failure was found in targeted checks.

## G. Git history

1. `2099b3646bcaebc298e21b8c0a7b9e1cde7949b6`
   - Message: `feat(stabilization): harden capability and session lifecycle`
   - Author: Maher Turki <maherturki25@gmail.com>
   - Committer: Maher Turki <maherturki25@gmail.com>
   - Files: backend capability/status, session lifecycle, KSeF code-list handling, and focused backend tests.

2. `32ec7c2597a03ec61bcfdeee16b039baab2ea851`
   - Message: `test(stabilization): add browser workflow and phase report`
   - Author: Maher Turki <maherturki25@gmail.com>
   - Committer: Maher Turki <maherturki25@gmail.com>
   - Files: frontend status/progress changes, Playwright configuration and workflow, Vitest isolation, package dependencies, and Phase 47 report.

## H. Remaining issues

Critical:
- None identified in the stabilization scope.

High:
- Complete multi-national validation, FatturaPA SdI rules, Peppol runtime artifacts, and XRechnung CIUS bundles remain incomplete or blocked.
- PDF/A-3 generation remains intentionally unsupported.

Medium:
- Representative cross-format visual PDF matrix is not fully automated.
- Multi-worker deployment remains explicitly unsupported.

Low:
- Existing Vitest/Vite configuration emits a future-compatible config-loader warning.
- Backend Ruff has two existing import-order findings in untouched files.

## I. Phase 48 readiness recommendation

**READY FOR FINAL RELEASE AUDIT — stabilization is complete, final checks remain.**

Evidence: Phase 47 implementation fixes are in place; backend pytest, frontend unit tests, ESLint, production build, and a real Playwright browser workflow pass. Remaining items are explicitly unsupported, documented, and no longer presented as successful validation or PDF/A-3 capability.
