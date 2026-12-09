# Privacy and Temporary Processing

INVOXA uses temporary-only processing. The system must not persist invoices or generated PDFs beyond the active session. Privacy claims must correspond to implemented controls and tests.

Implemented controls include random local session directories, TTL expiry and orphan cleanup, in-memory session metadata, no-store response headers, no database or permanent storage, and no external document-processing service. Chromium network requests are blocked for PDF rendering. No sensitive analytics or tracking may be added. These controls are not, by themselves, a claim of GDPR compliance.

Conversion PDFs are generated as HTTP responses; browser previews and downloads share the same Blob URL, which is revoked on replacement or unmount. Session cleanup runs for expired sessions and stale directories. No invoice content is logged.
