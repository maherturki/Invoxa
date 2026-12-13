# European Validation Implementation Matrix

| Country/profile | Syntax/profile version | Capability state | Implemented stages | Evidence/blocker |
|---|---|---|---|---|
| Cross-border EN 16931 UBL | UBL 2.1 | IMPLEMENTED_PARTIAL | Detection, parsing, pinned XSD gate, EN 16931 1.3.17, cross-field/monetary checks | UBL XSD license gate may remain unsupported |
| Cross-border EN 16931 CII | CII D16B | IMPLEMENTED_PARTIAL | Detection, parsing, D16B XSD, EN 16931 1.3.17, cross-field/monetary checks | Official conformance evidence limited |
| Peppol BIS Billing 3.0 | UBL 2.1 | DETECTED_ONLY | Exact profile identification | Peppol XSD/Schematron/code-list package blocked by license/provenance |
| Germany XRechnung | UBL/CII 3.0.2 | IMPLEMENTED_PARTIAL | Detection, parsing, partial bundled XSD/CIUS stages | Unsupported combinations and XSD/CIUS artifact gates remain explicit |
| Germany/France Factur-X and ZUGFeRD | CII D16B/PDF | DETECTED_ONLY | CII detection/parsing and PDF attachment inspection | Profile XSD/Schematron/hybrid package blocked |
| Italy FatturaPA | FatturaPA 1.2 | IMPLEMENTED_PARTIAL | Parsing/PDF, transmission/code-list subset | Official XSD/SdI business rules blocked or not implemented |
| Austria ebInterface | XML 6.1 | IMPLEMENTED_PARTIAL | Detection/parser/PDF | National XSD/business rules unsupported |
| Slovenia e-SLOG | 2.0 August 2020 | IMPLEMENTED_PARTIAL | Verified official XSD, implemented business-rule/code-list subsets, parser/PDF | No official Schematron or cryptographic signature verification |
| Czech Republic ISDOC | 6.0.2 | IMPLEMENTED_PARTIAL | Verified official XSD, parser/PDF | Pinned XSLT2 Schematron is not executed; signature cryptography/ISDOC.PDF unsupported |
| Spain Facturae | 3.2.2 | DETECTED_ONLY | Detection/parser/PDF | XSD/business/signature packages unsupported |
| Poland KSeF | FA(3) 1-0E | IMPLEMENTED_PARTIAL | Detection, parser, official 1-0E XSD | Business rules/code-list/submission unsupported |
| Netherlands NLCIUS/SI-UBL | UBL 2.0.3.14/CII 1.0.3.14 | IMPLEMENTED_PARTIAL | Detection, parsing, selected Schematron | Artifact redistribution review and unsupported combinations |
| Romania RO_CIUS | UBL 1.0.1 | DETECTED_ONLY | Exact 1.0.1 identification/parsing | National Schematron/code-list/CII artifacts unpinned |
| Croatia HR CIUS/eRačun | UBL/CII | NOT_IMPLEMENTED | Party-country scope warning | Exact 2026 package/KPD not established |
| Denmark OIOUBL | UBL | BLOCKED_BY_ARTIFACT_OR_LICENSE | No runtime parser/rule package | Official production package unreachable or unverified |
| Norway EHF | UBL/Peppol | BLOCKED_BY_ARTIFACT_OR_LICENSE | Shared Peppol detection only | National artifact/fixture not established |
| Finland Finvoice/TEAPPSXML | National XML | BLOCKED_BY_ARTIFACT_OR_LICENSE | No runtime package | Exact redistributable XSD/fixture/license evidence absent |
| Sweden Svefaktura/Peppol | Legacy XML/UBL | DETECTED_ONLY | Shared Peppol where exact profile exists | Svefaktura is legacy and no pinned package |
| Portugal CIUS-PT | UBL | BLOCKED_BY_ARTIFACT_OR_LICENSE | No runtime package | Current authoritative artifact package absent |
| Greece | Peppol BIS 3.0 | IMPLEMENTED_PARTIAL | Exact Peppol profile/country scope | Profile rules remain blocked; myDATA is separate |
| Belgium/Luxembourg/Ireland | Peppol BIS 3.0/national context | IMPLEMENTED_PARTIAL | Exact profile and synthetic country business checks where applicable | National profile packages remain separate |
| Latvia/Bulgaria/Slovakia | UBL/CII/Peppol | DETECTED_ONLY | Shared syntax and party-country scope | No separate runtime national package established |
| Estonia/Lithuania/Cyprus/Hungary/Malta | UBL/Peppol | DETECTED_ONLY | Shared syntax recognition | No separately verified national runtime package |

Capability states use the task definitions; no detection-only or partial item is a conformance claim.
