# Phase 24 — Denmark: OIOUBL

## Executive decision

**BLOCKED BY MISSING OFFICIAL ARTIFACTS**

No OIOUBL runtime parser or validation package was added. The work is documentation-only and explicitly blocks speculative OIOUBL 3.0 use.

## Official research

- NemHandel guidance lists OIOUBL 2.1 as the current production specification and OIOUBL 3.0 as a release candidate.
- On 14 January 2026, Erhvervsstyrelsen announced that OIOUBL 3.0 would not be released.
- OIOUBL 2.1 remains the production format while Denmark develops its future unified standard.
- Danish Peppol CIUS package `1.17.1` was released on 8 December 2026 for implementation on 14 December 2026.

## Unsupported capabilities

- OIOUBL 2.1 Invoice and CreditNote parsing.
- OIOUBL XSD validation.
- OIOUBL-specific Schematron.
- Danish OIOUBL code-list validation.
- Nemhandel BIS 4 parsing or validation.

## Artifact blocker

The official Erhvervsstyrelsen/NemHandel repository host was unreachable during this session. No exact OIOUBL 2.1 tag/commit, checksum, license package or official fixture could be pinned.

## Test results

No new runtime code was introduced, so no new synthetic fixtures or profile assertions were claimed. Existing full backend/frontend suites remain the applicable regression baseline.

## Security and privacy

No new XML parsing or network-processing surface was introduced.

## Remaining limitations

Future Nemhandel/BIS 4 support remains unsupported until a final specification and production-ready official artifacts are published and cleared.
