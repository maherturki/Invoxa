# PDF Rendering

## Pipeline

Normalized invoice data is passed to the backend-controlled Jinja2 HTML
template, rendered with print CSS, then converted to PDF bytes by a managed
Playwright Chromium browser. FastAPI returns those bytes with `application/pdf`
and no-store headers. The frontend creates one temporary Blob URL for both the
preview and download, and revokes it when the PDF is replaced or the viewer is
unmounted.

Invoice values are template data, never template source. Jinja autoescaping is
enabled for HTML; JavaScript is disabled; Chromium requests are intercepted and
aborted; the template has a restrictive Content Security Policy and no external
assets. The application does not allow invoice content to load remote resources.
Font rendering uses local system fonts (Noto in the supplied Linux image and
platform fonts for local development).

## Output behavior

- A4 with a configurable 10–30 mm page margin.
- Chromium print background, explicit print sizing, repeated table headers,
  row break avoidance, long-text wrapping, and page numbers.
- Multiple pages, optional fields, and large line tables.
- Decimal values are rendered from their normalized Decimal representation;
  source values and descriptions are not translated or recalculated.
- Static labels are available in English, French, German, Italian, and Dutch.
- Language selection affects labels only.

The current normalized model contains basic line, party, tax, totals, payment,
reference, and unmapped-field data. Parser coverage remains partial; the PDF
cannot show source fields that the existing parser does not expose. It does not
reconstruct unsupported source XML or generate PDF/A.

## Browser lifecycle and failure handling

FastAPI lifespan starts one Chromium process per application process and closes
it on shutdown. Each render receives a fresh isolated browser context and page.
A configurable semaphore limits concurrency. Rendering has a configurable
timeout; a timed-out page/context is closed and the API returns an error rather
than a success-shaped response. Browser startup failure is surfaced at startup.

## Setup

Local development:

```powershell
cd backend
python -m pip install -e ".[dev]"
python -m playwright install chromium
```

The repository Dockerfile installs Chromium and its Linux dependencies plus
Noto fonts. It does not require WeasyPrint, GTK, or Pango.

## Privacy and security

No database, cloud storage, or persistent invoice store is used. Uploaded data
and generated responses are handled in memory and random local temporary
session directories. Sessions expire after the configured TTL and their
directories are cleaned during normal operation and at expiry. HTTP responses
are marked no-store. Logs must not contain invoice content. These are technical
design controls, not a claim of GDPR compliance.
