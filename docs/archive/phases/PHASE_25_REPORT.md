# Phase 25 — Norway: EHF

## Executive decision

**DOCUMENTED ONLY**

EHF is UBL-based and closely related to Peppol BIS Billing. It should not be represented as a separate XML syntax or duplicate the existing generic UBL/Peppol stage.

## Official research

- EHF is the Norwegian Electronic Commerce Format, maintained by DFØ/Difi and based on CEN BII and UBL.
- Peppol BIS Billing 3.0 remains the shared cross-border syntax and validation framework.
- Existing INVOXA Peppol profile validation is already blocked by artifact/license evidence.
- No independently cleared Norwegian EHF-specific Schematron/XSD release was established.
- Norwegian regulation and invoice transmission/receipt are not equivalent to offline technical validation.

## Implemented capabilities

- Generic UBL parsing remains available.
- Generic Peppol identification remains available.
- No false EHF-specific success or compliance status is reported.

## Unsupported capabilities

- Separate EHF identification/profile validation.
- EHF-specific business rules.
- EHF self-billing implementation.
- ELMA or Access Point acceptance.
- Norwegian regulatory acceptance claims.

## Test results

No runtime EHF adapter or artifact was added. Existing UBL, Peppol and regression suites remain the applicable baseline.

## Remaining limitations

An independent EHF stage must be added only after exact production release, identifiers, XSD/Schematron provenance and fixture licenses are pinned.
