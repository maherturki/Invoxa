# Spain Facturae Support

Facturae 3.2.2 parsing and normalized PDF generation are implemented for the
`http://www.facturae.es/Facturae/2014/v3.2.2/Facturae` namespace.

The parser maps parties, invoice issue data, invoice totals, tax breakdowns,
lines, payment installments, corrective references and unmapped XML elements.
The parser does not imply XSD, official code-list or national business-rule
compliance. Official XSD/fixture provenance is not yet sufficient for executable
validation, and cryptographic signatures are detected only as present or absent;
they are not verified.

Facturae is kept separate from Crea y Crece, Veri*Factu and SII. This phase does
not submit or transmit invoices.
