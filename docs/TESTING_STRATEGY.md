# Testing Strategy

- Backend unit tests for health and isolated modules.
- Integration tests for request and temporary-processing lifecycles.
- Security tests for XML controls, traversal, upload limits, and cache behavior.
- Frontend lint, type, build, and focused component tests.
- Format conformance tests using official specifications and fixtures in later phases.

Frontend and backend test suites must remain runnable independently.

## Phase 3 coverage

Backend tests cover health, UBL conversion, parsing failure handling and PDF endpoint behavior. PDF success requires the host's WeasyPrint native runtime. Frontend tests cover upload validation and file removal. Additional official-fixture conformance tests require redistributable official artifacts.
