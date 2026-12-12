# Normalized Invoice and Document Model

The backend exposes a source-preserving normalized model. Monetary values are
represented by Python `Decimal`; parsers do not recalculate totals or infer a
credit note from negative amounts. FatturaPA tax bases and tax amounts are
summed only from its supplied `DatiRiepilogo` entries; they are not recomputed
from line items. Original XML codes, dates and identifier strings remain
available alongside normalized semantics.

## Document identity

`document_type` is one of `invoice`, `credit_note`, `debit_note`, `correction`,
`cancellation`, `reversal`, `proforma`, `advance`, `self_billed`, `other`, or
`unknown`. It is derived from the source document element and/or its defined
document-type code. Where evidence is missing or unrecognized the model does
not invent a national meaning. The original code and source description are
available as `source_document_type_code` and
`source_document_type_description`; the legacy `invoice_type` field remains
for API compatibility.

`preceding_invoice_references` stores the original identifier, issue date,
document type code, source path, and serialized source node where available;
format-specific identifiers remain attached to the reference. Line-level preceding
document identifiers are retained separately. Other typed references are
available through `document_references`, while the legacy string `references`
list is unchanged. Delivery data is represented by `delivery`. Amounts with
explicit source currency attributes are retained in `source_currency_amounts`
in addition to the existing document-currency totals, with source paths.

## Source preservation

`UnmappedField` retains the source label, serialized value, source path, and
available parent/namespace context. Parser adapters continue to map known
fields semantically and preserve extensions that they do not map. The model
does not claim that every optional extension in every national specification
has a dedicated normalized field; those fields must remain in structured
unmapped data where the adapter encounters them. Technical unmapped data is
not automatically printed in generated PDFs.

## Adapter coverage and limits

- UBL and CII document-type codes use UN/EDIFACT 1001 mappings where handled;
  UBL `CreditNote` is identified directly from its root element.
- FatturaPA preserves `TipoDocumento`, maps official ordinary, advance,
  credit/debit, self-billing and other codes, and retains linked-invoice
  references. It maps line adjustments, VAT summaries, payment method and
  condition codes, payment amounts and due dates, and withholding entries. For
  a batch with multiple `FatturaElettronicaBody` elements, only the first
  document is normalized; additional bodies are preserved as unmapped XML
  rather than merged into that invoice.
- FatturaPA validation reports XML syntax, the limited verified 1.2.3 XSD
  enumeration check, and the blocked XSD/business-rule stages separately.
  Public availability of an XSD does not establish redistribution permission
  or SdI acceptance.
- KSeF preserves `RodzajFaktury`, maps correction variants, correction reason,
  correction type/period and preceding-invoice references; corrected-party
  snapshots remain in structured unmapped fields.
- ISDOC preserves its source type code and maps original-document and
  line-reference links.
- ebInterface uses its source document type and cancellation reference
  structure; e-SLOG uses its BGM document code.
- Other format-specific fields remain subject to each adapter's documented
  mapping coverage. Parsing and PDF generation do not imply profile or legal
  compliance.

The model is additive: existing parser fields and response properties remain
available. New structured fields are included in conversion API responses.
