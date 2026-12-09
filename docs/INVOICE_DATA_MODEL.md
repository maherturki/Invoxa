# Invoice Data Model

The normalized model will distinguish document identity, parties, lines, allowances, charges, taxes, totals, payment information, attachments, and unmapped fields.

Each source field retains its original value and source path. Presentation formatting must not alter underlying values. Unsupported fields must remain visible or carry an explicit unmapped status; they must never be silently discarded.
