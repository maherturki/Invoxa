# Factur-X / ZUGFeRD Validation Test Report

Hybrid-PDF regression coverage verifies embedded XML extraction, exact
Factur-X/ZUGFeRD profile identification, checksum preservation, PDF `/AF`
relationship and XML MIME metadata. Missing relationship/MIME metadata fails
`hybrid_consistency_status`; malformed and duplicate XML attachments remain
rejected. Generic PDF/A-3 status is reported separately.

Phase 21 adds exact ZUGFeRD 2.6 / 2.0 identifier-family checks for MINIMUM, BASIC WL, BASIC and EXTENDED.

No official 1.10 fixture package is bundled until redistribution terms are cleared.
Profile-specific XSD/Schematron validation remains unsupported until the current
official package and redistribution terms are verified.
