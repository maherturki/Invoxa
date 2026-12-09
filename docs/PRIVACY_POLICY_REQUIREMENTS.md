# Privacy and Temporary Processing

Phase 1 establishes temporary-only processing. The system must not persist invoices or generated PDFs. Privacy claims must correspond to implemented controls and tests.

Required controls include temporary storage cleanup, abandoned-job cleanup, no sensitive logging, appropriate cache headers, and no sensitive analytics or tracking. No database or permanent storage may be introduced for convenience.

Phase 3 uses random local temporary directories and in-memory session metadata. Conversion PDFs are generated as HTTP responses; browser previews use Blob URLs and revoke them on replacement or unmount. Session cleanup runs for expired sessions.
