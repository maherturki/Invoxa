# Frontend Architecture

The frontend uses Next.js App Router, TypeScript, Tailwind CSS, next-intl, React, and Lucide icons.

## Routes

The `/[locale]` route establishes English, French, German, Italian, and Dutch interface localization. Website locale is independent from PDF presentation language.

## Feature organization

- `features/conversion`: conversion workflow coordination.
- `features/invoice-preview`: normalized invoice data display.
- `features/pdf-preview`: display and download of the generated PDF.

The PDF preview and downloaded file must originate from the same Blob. Blob URLs must be revoked when no longer needed.
