# Netherlands Validation Test Report

The official test repository was inspected at commit `3d45173eb4f9e88783c860798afca890fccc8692`. It has no date tag; this commit updates KVK, OIN, VAT, and establishment-format checks.

The copied fixtures were verified byte-for-byte against the official testset. The credit-note file was copied from `SI-UBL-2.0_BR-NL-8_ok_381.xml` and has a UBL `CreditNote` root.

SaxonCHE 13.1.1 successfully compiled and transformed all three official positive artifacts. BR-NL-36 and CII BR-NL-36 are `flag="warning"` findings and are reported as warnings, not errors.
