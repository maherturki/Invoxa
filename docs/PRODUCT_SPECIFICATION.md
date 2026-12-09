# INVOXA Product Specification

INVOXA, by OPTIFLOW, converts electronic invoices into readable PDF documents. The product is not an accounting system, invoice manager, XML editor, AI extraction platform, or document archive.

## Data preservation

Source invoice values are preserved exactly. INVOXA must never translate or rewrite invoice content, correct values, invent missing values, or silently discard fields. Website and PDF language settings only translate presentation labels.

## Conversion workflow

1. Upload an electronic invoice.
2. Detect syntax, country, specification, profile, and version.
3. Parse and validate the source.
4. Create a readable normalized preview.
5. Let the user select an independent PDF presentation language.
6. Generate a PDF and the same PDF Blob for preview and download.

## MVP exclusions

The MVP excludes authentication, accounts, databases, Azure services, AI, external processing APIs, permanent storage, and invoice backups.
