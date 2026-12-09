# Security Requirements

- Enforce HTTPS in deployed environments.
- Create secure temporary directories with random per-request identifiers.
- Inspect file content independently of filename extension.
- Apply file size limits and safe filename handling.
- Prevent path traversal.
- Disable XML DTD processing and external entity/resource resolution.
- Treat uploaded XML and embedded PDF/XML as untrusted.
- Use cache-control headers that prevent sensitive processing responses from being stored.
- Delete temporary files promptly and clean abandoned jobs.
- Never log invoice contents or sensitive document metadata.
- Do not place sensitive invoice data in analytics or telemetry.
- Avoid unnecessary third-party trackers.
- Apply rate limiting and dependency vulnerability scanning.
- Add security regression tests.
