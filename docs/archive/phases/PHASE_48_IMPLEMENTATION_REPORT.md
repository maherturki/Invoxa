# INVOXA — Phase 48 Implementation Report

**Implementation date:** 2026-12-12

## Executive summary

Phase 48 adds an implemented generic PDF/A-3B output path. The implementation:

- renders the invoice with the existing isolated Chromium pipeline;
- preserves and embeds the original XML payload for the active session;
- adds PDF/A-3 identification XMP metadata;
- adds an sRGB ICC output intent where the Windows system profile is available;
- adds an associated-file XML attachment with `/AFRelationship /Alternative`;
- links the attachment through the catalog `/AF` array;
- exposes ordinary and PDF/A-3 output choices separately in the API and frontend;
- reports independent VeraPDF verification status in response headers.

This is not a claim of Factur-X/ZUGFeRD hybrid conformance or national acceptance.
Profile-specific hybrid output remains unsupported until an authoritative,
redistribution-cleared package and independent profile verification are available.

## Verification

- Focused PDF/session/conversion tests: 18 passed.
- Full backend suite: 264 passed.
- Backend Ruff: passed.
- Frontend unit tests: 22 passed.
- Frontend lint: passed.
- Frontend production build: passed.

## Remaining genuine blockers

- VeraPDF is not bundled or configured by default, so independent conformance
  validation is `UNSUPPORTED` until `VERAPDF_EXECUTABLE` is configured.
- PDF/A-3B conformance should be established independently before public
  conformance claims.
- Factur-X/ZUGFeRD profile-specific CII validation and hybrid package evidence
  remain incomplete.
