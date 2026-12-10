# Phase 16 Pre-Launch Report

## Executive summary

**DEPLOYMENT READY WITH LIMITATIONS**

The application can be prepared for a one-process staging deployment. Public
deployment remains an explicit product-owner authorization and the unresolved
third-party licensing items require commercial review.

## Deployment architecture

The recommended initial architecture uses:

- One FastAPI/Uvicorn worker.
- A separate Next.js frontend.
- HTTPS at the reverse proxy or platform edge.
- Process-local temporary sessions.
- No database or shared invoice storage.

## Configuration changes

- Added `CORS_ORIGINS`.
- Production settings reject wildcard CORS and localhost HTTP origins.
- Added `backend/.env.production.example` with no secrets.
- CI now runs frontend tests and backend formatting checks.

## Security and privacy

The existing secure XML, Chromium, no-store, session isolation and cleanup
controls remain in place. Upload handling now rejects unsupported extensions
and XML/PDF content mismatches.

## Licensing

Playwright is Apache-2.0. SaxonCHE 13.1.1 open-source Home Edition is used with
`license=False`; commercial deployment implications require review. Chromium
and third-party validation-artifact redistribution items are documented in
`RELEASE_LICENSE_CLEARANCE.md`.

## Resource readiness

The initial staging recommendation is one backend process, 2 CPU cores, 2 GB
RAM minimum and 4 GB recommended. PDF concurrency remains configurable from 1
to 8 and should start at 1 or 2.

## Remaining blockers

- SaxonCHE commercial-distribution review.
- Chromium redistribution notice review.
- Peppol/Factur-X/FatturaPA/ebInterface redistribution decisions.
- Product-owner privacy policy, terms and support decisions.
- Final domain and HTTPS provisioning decisions.

These are deployment-review items, not demonstrated runtime privacy defects.
