# Peppol BIS Billing Coverage

## Release selection

As of 2026-12-12, OpenPeppol's most recent published tag is `3.1.0`
(published 2026-12-02; commit
`35f81dfd97a01043af84e4c546686fd6ff824877`). It becomes mandatory from
2027-02-22. The current applicable release before that date is tag `3.0.22`
(published 2026-11-04; commit
`38d693d71d28d813781323a6ca97324edcc4d239`). Runtime selection changes to
3.1.0 on 2027-02-22. OpenPeppol has not stated a separate mandatory date for
3.0.22: it is selected as the latest published release until the 3.1.0
mandatory transition, not asserted as independently mandatory. A release with
no registered selection date is never substituted silently.

The Peppol customization identifier remains the BIS Billing 3.0 identifier
across these patch releases:

`urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0`

Profile 01, `urn:fdc:peppol.eu:2017:poacc:billing:01:1.0`, applies to UBL
Invoice and CreditNote. Profile 02,
`urn:peppol:bis:billing_with_response`, applies to UBL Invoice only. Exact
identifier matching is required; incomplete, conflicting, or unsupported
identifiers are not selected as Peppol. CII is not Peppol BIS Billing syntax.

## Validation and licensing

The shared adapter reuses the existing UBL parse path. Syntax, UBL XSD,
EN 16931, Peppol, and country-specific outcomes are reported separately.
Generic UBL or EN 16931 validation cannot be presented as a successful
Peppol result.

Peppol profile rules and Peppol-specific code lists remain `UNSUPPORTED`.
The BIS documentation states that the specification may not be modified,
redistributed, sold, or repackaged without prior OpenPeppol consent. The
official rules build has no redistribution-cleared license/NOTICE package
registered in this repository. No Schematron or Peppol code-list artifacts
are bundled or executed. The selected release/version is exposed for trace
ability, but it does not claim that a rules artifact ran.

UBL XSD licensing remains a separately governed OASIS blocker. The independently
licensed EN 16931 stage may run without implying Peppol conformance.

## Belgium

The Belgian official portal states that structured e-invoices are mandatory
for covered VAT-liable domestic B2B transactions from 2026-01-01. The European
Commission factsheet identifies Peppol BIS Billing as the Belgian route and
states that no additional national CIUS is needed.

The Belgian FPS Finance developer FAQ separately documents these domestic
format rules, implemented for BE-to-BE UBL Invoice and CreditNote:

- If the document currency is not EUR, state the VAT total in EUR using
  `TaxCurrencyCode` and a document-level `TaxTotal`.
- For reverse-charge category AE, include the required VAT clause as an
  invoice `Note` or `TaxExemptionReason` text.

These are country checks, not duplicates of the shared Peppol rule package.
The checks do not claim to verify the complete Belgian VAT treatment, exact
legal clause wording, transaction scope, or Peppol network delivery.

Sources:

- [Belgian structured e-invoicing portal](https://einvoice.belgium.be/en/article/structured-electronic-invoices-between-companies-are-compulsory-2026)
- [Belgian developer FAQ](https://einvoice.belgium.be/en/FAQ/specific-questions-about-e-invoicing), questions 11 and 13
- [European Commission Belgium factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108877/eInvoicing+in+Belgium)

## Luxembourg

Luxembourg requires suppliers to public procurement contracts to issue EN
16931-compliant e-invoices. The Commission factsheet says Peppol is the
operating network, the Peppol CIUS is used, and there is no separate national
CIUS or extension. UBL 2.1 and UN/CEFACT CII are identified as syntaxes in the
factsheet; this implementation claims Peppol only for UBL.

An invoice's XML does not establish that its buyer is a Luxembourg public
contracting authority or that it concerns a covered contract. The country
stage therefore reports no additional national rule for Luxembourg instead
of inferring B2G applicability. Shared EN 16931 and Peppol stages remain
independently visible, and the Peppol stage remains blocked as above.

Sources:

- [European Commission Luxembourg factsheet](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108893/eInvoicing+in+Luxembourg)
- [Luxembourg public e-invoicing portal](https://guichet.public.lu/en/entreprises/commerce/marches-publics/facturation/emission-facture-electronique-marche-public-contrat-concession.html)

No access point, SMP/SML, participant registration, transmission, or delivery
service is implemented.
