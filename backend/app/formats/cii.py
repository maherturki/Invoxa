from lxml import etree

from app.formats.base import (
    append_unmapped,
    attribute,
    child,
    children,
    decimal_or_none,
    node_text,
    text_child,
    text_path,
    untdid_document_type,
    xml_value,
)
from app.normalization.invoice_model import (
    CurrencyAmount,
    DeliveryDetails,
    DocumentReference,
    InvoiceAdjustment,
    InvoiceLine,
    InvoiceModel,
    MonetaryTotals,
    Party,
    Payment,
    SupportingDocument,
    TaxBreakdown,
    UnmappedField,
)


def _date(value: etree._Element | None) -> str | None:
    return text_path(value, "DateTimeString")


def _party(trade_party: etree._Element | None) -> Party:
    if trade_party is None:
        return Party()
    address = child(trade_party, "PostalTradeAddress")
    contact = child(trade_party, "DefinedTradeContact")
    tax_registrations = children(trade_party, "SpecifiedTaxRegistration")
    tax_identifiers = []
    for registration in tax_registrations:
        identifier = child(registration, "ID")
        tax_identifiers.append(
            (attribute(identifier, "schemeID"), node_text(identifier))
        )
    country = text_child(address, "CountryID")
    return Party(
        name=text_child(trade_party, "Name"),
        address_lines=[
            value
            for value in (
                text_child(address, "LineOne"),
                text_child(address, "LineTwo"),
                text_child(address, "CityName"),
                text_child(address, "PostcodeCode"),
            )
            if value
        ],
        tax_id=next(
            (value for scheme, value in tax_identifiers if scheme in {"FC", "FI"}),
            None,
        ),
        vat_id=next(
            (value for scheme, value in tax_identifiers if scheme == "VA"),
            tax_identifiers[0][1] if tax_identifiers else None,
        ),
        email=text_path(contact, "EmailURIUniversalCommunication", "URIID"),
        phone=text_path(contact, "TelephoneUniversalCommunication", "CompleteNumber"),
        country_code=country,
    )


def _line(
    node: etree._Element,
) -> tuple[InvoiceLine, list[InvoiceAdjustment]]:
    document = child(node, "AssociatedDocumentLineDocument")
    product = child(node, "SpecifiedTradeProduct")
    agreement = child(node, "SpecifiedLineTradeAgreement")
    delivery = child(node, "SpecifiedLineTradeDelivery")
    settlement = child(node, "SpecifiedLineTradeSettlement")
    monetary = child(settlement, "SpecifiedTradeSettlementLineMonetarySummation")
    tax = child(settlement, "ApplicableTradeTax")
    price = child(agreement, "NetPriceProductTradePrice")

    identifiers = [
        value
        for value in (
            text_child(product, "GlobalID"),
            text_child(product, "SellerAssignedID"),
            text_child(product, "BuyerAssignedID"),
        )
        if value
    ]
    quantity = child(delivery, "BilledQuantity")
    line = InvoiceLine(
        position=text_child(document, "LineID"),
        description=text_child(product, "Name") or "",
        quantity=node_text(quantity),
        unit=attribute(quantity, "unitCode"),
        unit_price=decimal_or_none(text_child(price, "ChargeAmount")),
        net_amount=decimal_or_none(text_child(monetary, "LineTotalAmount")),
        tax_rate=decimal_or_none(text_child(tax, "RateApplicablePercent")),
        tax_amount=decimal_or_none(text_child(tax, "CalculatedAmount")),
        product_identifiers=identifiers,
    )
    adjustments = []
    for adjustment in children(settlement, "SpecifiedTradeAllowanceCharge"):
        indicator = text_path(adjustment, "ChargeIndicator", "Indicator")
        adjustments.append(
            InvoiceAdjustment(
                kind="charge" if (indicator or "").lower() == "true" else "discount",
                reason=text_child(adjustment, "Reason"),
                amount=decimal_or_none(text_child(adjustment, "ActualAmount")),
                tax_rate=decimal_or_none(
                    text_path(adjustment, "CategoryTradeTax", "RateApplicablePercent")
                ),
            )
        )
    return line, adjustments


def parse_cii(root: etree._Element) -> InvoiceModel:
    document = child(root, "ExchangedDocument")
    transaction = child(root, "SupplyChainTradeTransaction")
    agreement = child(transaction, "ApplicableHeaderTradeAgreement")
    delivery_node = child(transaction, "ApplicableHeaderTradeDelivery")
    settlement = child(transaction, "ApplicableHeaderTradeSettlement")
    summation = child(settlement, "SpecifiedTradeSettlementHeaderMonetarySummation")
    payment_terms = child(settlement, "SpecifiedTradePaymentTerms")

    line_nodes = children(transaction, "IncludedSupplyChainTradeLineItem")
    lines: list[InvoiceLine] = []
    adjustments: list[InvoiceAdjustment] = []
    for node in line_nodes:
        line, line_adjustments = _line(node)
        lines.append(line)
        adjustments.extend(line_adjustments)

    taxes: list[TaxBreakdown] = []
    for tax in children(settlement, "ApplicableTradeTax"):
        taxes.append(
            TaxBreakdown(
                category=text_child(tax, "CategoryCode"),
                tax_rate=decimal_or_none(text_child(tax, "RateApplicablePercent")),
                taxable_amount=decimal_or_none(text_child(tax, "BasisAmount")),
                tax_amount=decimal_or_none(text_child(tax, "CalculatedAmount")),
            )
        )

    payments: list[Payment] = []
    for means in children(settlement, "SpecifiedTradeSettlementPaymentMeans"):
        account = child(means, "PayeePartyCreditorFinancialAccount")
        institution = child(means, "PayeeSpecifiedCreditorFinancialInstitution")
        payments.append(
            Payment(
                iban=text_child(account, "IBANID"),
                bic=text_child(institution, "BICID"),
                reference=text_child(means, "PaymentReference"),
            )
        )
    for terms in children(settlement, "SpecifiedTradePaymentTerms"):
        description = text_child(terms, "Description")
        if description:
            payments.append(Payment(terms=description))

    for adjustment in children(settlement, "SpecifiedTradeAllowanceCharge"):
        indicator = text_path(adjustment, "ChargeIndicator", "Indicator")
        actual_amount = text_child(adjustment, "ActualAmount")
        reason = text_child(adjustment, "Reason")
        adjustments.append(
            InvoiceAdjustment(
                kind="charge" if (indicator or "").lower() == "true" else "discount",
                reason=reason,
                amount=decimal_or_none(actual_amount),
                tax_rate=decimal_or_none(
                    text_path(adjustment, "CategoryTradeTax", "RateApplicablePercent")
                ),
            )
        )

    order = child(agreement, "BuyerOrderReferencedDocument")
    contract = child(agreement, "ContractReferencedDocument")
    references = [
        value
        for value in (
            text_child(order, "IssuerAssignedID"),
            text_child(contract, "IssuerAssignedID"),
        )
        if value
    ]
    supporting_documents = [
        SupportingDocument(
            identifier=text_child(node, "IssuerAssignedID"),
            description=text_child(node, "Name"),
        )
        for node in children(agreement, "AdditionalReferencedDocument")
    ]
    document_references: list[DocumentReference] = []
    preceding_invoice_references: list[DocumentReference] = []
    for parent in (agreement, settlement):
        for node in children(parent, "InvoiceReferencedDocument"):
            identifier = text_child(node, "IssuerAssignedID")
            if identifier:
                date_node = child(node, "FormattedIssueDateTime")
                reference = DocumentReference(
                    identifier=identifier,
                    reference_type="preceding_invoice",
                    issue_date=_date(date_node),
                    document_type_code=text_child(node, "TypeCode"),
                    description=text_child(node, "Name"),
                    source_path=node.getroottree().getpath(node),
                    source_data=xml_value(node),
                )
                document_references.append(reference)
                preceding_invoice_references.append(reference)
    delivery_party = child(delivery_node, "ShipToTradeParty")
    delivery_address = child(delivery_party, "PostalTradeAddress")
    delivery_event = child(delivery_node, "ActualDeliverySupplyChainEvent")
    delivery_occurrence = child(delivery_event, "OccurrenceDateTime")
    delivery = (
        DeliveryDetails(
            name=text_child(delivery_party, "Name"),
            address_lines=[
                value
                for value in (
                    text_child(delivery_address, "LineOne"),
                    text_child(delivery_address, "LineTwo"),
                    text_child(delivery_address, "CityName"),
                    text_child(delivery_address, "PostcodeCode"),
                )
                if value
            ],
            country_code=text_child(delivery_address, "CountryID"),
            delivery_date=_date(delivery_occurrence),
            source_path=delivery_node.getroottree().getpath(delivery_node),
            source_data=xml_value(delivery_node),
        )
        if delivery_node is not None
        else None
    )
    unmapped_fields: list[UnmappedField] = []
    for line_node in line_nodes:
        product = child(line_node, "SpecifiedTradeProduct")
        append_unmapped(
            unmapped_fields,
            product,
            ("ApplicableProductCharacteristic", "OriginTradeCountry"),
        )
        line_settlement = child(line_node, "SpecifiedLineTradeSettlement")
        append_unmapped(
            unmapped_fields,
            line_settlement,
            ("BillingSpecifiedPeriod", "SpecifiedTradeAllowanceCharge"),
        )

    issue_date_node = child(document, "IssueDateTime")
    issue_date = _date(issue_date_node)
    source_type_code = text_child(document, "TypeCode")
    source_currency_amounts: list[CurrencyAmount] = []
    for name in ("TaxBasisTotalAmount", "TaxTotalAmount", "GrandTotalAmount", "DuePayableAmount"):
        amount_node = child(summation, name)
        amount = decimal_or_none(node_text(amount_node))
        currency = attribute(amount_node, "currencyID")
        if amount is not None and currency is not None:
            source_currency_amounts.append(
                CurrencyAmount(
                    amount_type=name,
                    amount=amount,
                    currency=currency,
                    source_path=amount_node.getroottree().getpath(amount_node),
                )
            )
    return InvoiceModel(
        document_title="Invoice",
        invoice_number=text_child(document, "ID"),
        invoice_type=source_type_code,
        document_type=untdid_document_type(source_type_code),
        source_document_type_code=source_type_code,
        source_document_type_description=text_child(document, "Name"),
        issue_date=issue_date,
        due_date=text_path(payment_terms, "DueDateDateTime", "DateTimeString"),
        currency=text_child(settlement, "InvoiceCurrencyCode"),
        purchase_order=text_child(order, "IssuerAssignedID"),
        contract_reference=text_child(contract, "IssuerAssignedID"),
        seller=_party(child(agreement, "SellerTradeParty")),
        buyer=_party(child(agreement, "BuyerTradeParty")),
        lines=lines,
        adjustments=adjustments,
        taxes=taxes,
        totals=MonetaryTotals(
            net_amount=decimal_or_none(text_child(summation, "TaxBasisTotalAmount")),
            tax_amount=decimal_or_none(text_child(summation, "TaxTotalAmount")),
            gross_amount=decimal_or_none(text_child(summation, "GrandTotalAmount")),
            amount_due=decimal_or_none(text_child(summation, "DuePayableAmount")),
        ),
        payment=payments[0] if payments else Payment(),
        payments=payments,
        delivery=delivery,
        notes=[
            value
            for note in children(document, "IncludedNote")
            if (value := text_child(note, "Content")) is not None
        ],
        references=references,
        document_references=document_references,
        preceding_invoice_references=preceding_invoice_references,
        source_currency_amounts=source_currency_amounts,
        supporting_documents=supporting_documents,
        unmapped_fields=unmapped_fields,
    )
