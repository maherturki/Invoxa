# Phase 27 — Sweden: Svefaktura and Current E-Invoicing

## Executive decision

**DOCUMENTED ONLY**

The current Swedish standard is Peppol BIS e-handel / Peppol BIS Billing 3.0. Svefaktura 1.0 is legacy only and is not implemented as a current standard.

## Official research

- SFTI published a Swedish implementation guide for Peppol BIS e-handel on 6 October 2026.
- The guide confirms that Peppol BIS specifications and UBL syntax are the recommended shared basis.
- SFTI's guidance supplements, but does not replace, Peppol specifications.
- Existing INVOXA Peppol identification and generic UBL infrastructure should be reused.
- No verified official Svefaktura 1.0 XSD, fixture, business-rule package or redistribution license was established.

## Implemented capabilities

- No duplicate Swedish validation stage was created.
- Existing generic Peppol BIS Billing and UBL functionality remains the applicable implementation.
- Sweden is documented as a Peppol/BIS country rather than a separate synthetic national profile.

## Unsupported or legacy-only capabilities

- Svefaktura 1.0 parser.
- Svefaktura 1.0 XSD/business-rule validation.
- Any claim that Svefaktura is the current Swedish general standard.
- Swedish contractual acceptance or e-invoice legal-compliance claims.

## Test results

No runtime Swedish format adapter was added. Existing Peppol regression fixtures and full backend/frontend suites remain applicable.
