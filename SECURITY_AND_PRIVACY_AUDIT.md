# Security and Privacy Audit

## Privacy controls

- No application database or account system.
- No cloud storage or external document-processing API.
- No AI or invoice-content analytics integration.
- Session metadata and original input are temporary and expire.
- Original file bytes are stored only inside a session workspace.
- PDF responses use `Cache-Control: no-store`.
- Invoice content is not logged by application code.

## XML security

All XML parsing uses lxml parsers configured with:

- `resolve_entities=False`
- `no_network=True`
- `load_dtd=False`
- `recover=False`

## PDF security

Chromium is launched headlessly with isolated contexts, JavaScript disabled,
service workers blocked and every network route aborted. HTML originates from
a local escaped Jinja2 template. Rendering timeout and concurrency limits are
configured.

## Session security

Session IDs use UUID-derived hex values and session directories use random
temporary names. Session lookup is in memory and directory access is isolated.
Expired sessions are removed and startup/recurrent cleanup removes stale
directories. `original.bin` and session metadata are deleted with the session
directory.

## Remaining concerns

- Session storage is process-local and not shared across multiple workers.
- CORS origins are configurable and should be explicitly set for production.
- GDPR compliance is not claimed; legal and technical data-processing
  obligations require separate review.
