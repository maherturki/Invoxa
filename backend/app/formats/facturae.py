from lxml import etree

from app.formats.base import (
    child,
    children,
    decimal_or_none,
    node_text,
    text_child,
    xml_value,
)
from app.normalization.invoice_model import (
    DocumentReference,
    InvoiceLine,
    InvoiceModel,
    MonetaryTotals,
    Party,
    Payment,
    TaxBreakdown,
    UnmappedField,
)


_KNOWN_ELEMENTS = {
    "Facturae", "FileHeader", "SchemaVersion", "Modality", "InvoiceIssuerType",
    "Batch", "BatchIdentifier", "InvoicesCount", "InvoicesAmount", "InvoicesCurrency",
    "Parties", "SellerParty", "BuyerParty", "TaxIdentification",
    "PersonTypeCode", "ResidenceTypeCode", "TaxIdentificationNumber",
    "PartyIdentification", "ID", "BookKeepingReference", "LegalEntity",
    "CorporateName", "TradeName", "RegistrationData", "Book", "RegisterOfCompaniesLocation",
    "Sheet", "Folio", "Section", "Volume", "OtherRegistrationData",
    "Individual", "Name", "FirstSurname", "SecondSurname",
    "AddressInSpain", "Address", "PostCode", "Town", "Province", "CountryCode",
    "OverseasAddress", "ContactDetails", "Telephone", "TeleFax", "WebAddress",
    "ElectronicMail", "ContactPersons", "CnoCnae", "INECode",
    "Invoices", "Invoice", "InvoiceHeader", "InvoiceNumber", "InvoiceSeriesCode",
    "InvoiceDocumentType", "InvoiceClass",
    "Corrective", "InvoiceIssueData", "IssueDate", "OperationDate", "PlaceOfIssue",
    "InvoicingPeriod", "StartDate", "EndDate", "InvoiceCurrencyCode",
    "TaxCurrencyCode", "LanguageName",
    "ExchangeRateDetails", "ExchangeRate", "ExchangeRateDate",
    "TaxesOutputs", "TaxesWithheld", "Tax", "TaxTypeCode", "TaxRate",
    "TaxableBase", "TotalAmount", "TaxAmount", "SpecialTaxableBase",
    "SpecialTaxAmount", "EquivalenceSurcharge", "EquivalenceSurchargeAmount",
    "InvoiceTotals", "TotalGrossAmount", "TotalGeneralDiscounts",
    "TotalGeneralSurcharges", "TotalGrossAmountBeforeTaxes", "TotalTaxOutputs",
    "TotalTaxesWithheld", "InvoiceTotal", "AmountsWithheld",
    "TotalOutstandingAmount", "TotalExecutableAmount",
    "Items", "InvoiceLine", "ReceiverContractReference", "ReceiverContractDate",
    "ReceiverTransactionReference", "ReceiverTransactionDate", "FileReference",
    "FileDate", "DeliveryNotesReferences", "DeliveryNote", "DeliveryNoteNumber",
    "DeliveryNoteDate", "ItemDescription", "Quantity", "UnitOfMeasure",
    "UnitPriceWithoutTax", "TotalCost", "DiscountsAndRebates",
    "Discount", "DiscountReason", "DiscountRate", "DiscountAmount",
    "Charges", "Charge", "ChargeReason", "ChargeRate", "ChargeAmount",
    "GrossAmount", "Subsidies", "Subsidy", "SubsidyReason", "SubsidyAmount",
    "ReimbursableExpenses", "ReimbursableExpense", "ReimbursableExpenseDescription",
    "ReimbursableExpenseAmount",
    "PaymentDetails", "Installment", "InstallmentDueDate", "InstallmentAmount",
    "PaymentMeans", "AccountToBeCredited", "IBAN", "BankCode", "BranchCode",
    "BIC", "OverseasBankAccount", "AccountNumber",
    "CollectionData", "CollectionDate", "CollectionAmount",
    "LegalLiterals", "LegalReference", "AdditionalData", "RelatedInvoice",
    "Attachment", "AttachmentFormat", "AttachmentName", "AttachmentDescription",
    "ReasonCode", "ReasonDescription", "CorrectionMethod", "CorrectionMethodDescription",
    "PeriodicBilling", "BillingPeriod", "PeriodStart", "PeriodEnd",
}


def _party(container: etree._Element | None) -> Party:
    if container is None:
        return Party()
    tax = child(container, "TaxIdentification")
    person = child(container, "Individual")
    legal = child(container, "LegalEntity")
    identification = child(container, "PartyIdentification")
    address = child(container, "AddressInSpain")
    if address is None:
        address = child(container, "OverseasAddress")
    contact = child(container, "ContactDetails")
    person_name = " ".join(
        value
        for value in (
            text_child(person, "Name"),
            text_child(person, "FirstSurname"),
            text_child(person, "SecondSurname"),
        )
        if value
    )
    country_code = (
        text_child(address, "CountryCode")
        or (text_child(address, "CountryCode") if address is not None else None)
    )
    vat_number = text_child(tax, "TaxIdentificationNumber")
    return Party(
        name=text_child(legal, "CorporateName") or person_name or None,
        address_lines=[
            value
            for value in (
                text_child(address, "Address"),
                text_child(address, "Town"),
                text_child(address, "Province"),
                text_child(address, "PostCode"),
            )
            if value
        ],
        tax_id=vat_number,
        vat_id=vat_number,
        email=text_child(contact, "ElectronicMail"),
        phone=text_child(contact, "Telephone"),
        country_code=country_code,
        source_identifiers={
            name: value
            for name, value in (
                ("person_type", text_child(tax, "PersonTypeCode")),
                ("residence_type", text_child(tax, "ResidenceTypeCode")),
                ("party_id", text_child(identification, "ID")),
                ("bookkeeping_reference", text_child(container, "BookKeepingReference")),
                ("trade_name", text_child(legal, "TradeName")),
            )
            if value
        },
    )


def _append_unmapped(
    target: list[UnmappedField],
    node: etree._Element,
) -> None:
    for child_node in node:
        if not isinstance(child_node.tag, str):
            continue
        name = etree.QName(child_node).localname
        if name not in _KNOWN_ELEMENTS:
            target.append(
                UnmappedField(
                    label=name,
                    value=xml_value(child_node),
                    source_path=child_node.getroottree().getpath(child_node),
                    context={
                        "parent": etree.QName(node).localname,
                        "namespace": etree.QName(child_node).namespace or "",
                    },
                )
            )
        else:
            _append_unmapped(target, child_node)


def _document_type(invoice_class: str | None) -> tuple[str, str]:
    code = (invoice_class or "").strip().upper()
    if code in {"CR", "CO", "OR", "RC", "RA", "RS"}:
        return "correction", "Correction"
    if code in {"CN", "CD"}:
        return "credit_note", "Credit note"
    if code in {"OO", "OD", "OC", "FC", "FA"}:
        return "invoice", "Invoice"
    return "unknown", "Unknown"


def parse_facturae(root: etree._Element) -> InvoiceModel:
    header = child(root, "FileHeader")
    parties = child(root, "Parties")
    if header is None:
        raise ValueError("Facturae FileHeader is missing.")
    seller = _party(child(parties, "SellerParty"))
    buyer = _party(child(parties, "BuyerParty"))

    invoices = child(root, "Invoices")
    invoice = child(invoices, "Invoice")
    if invoice is None:
        raise ValueError("Facturae Invoices/Invoice is missing.")
    invoice_header = child(invoice, "InvoiceHeader")
    issue_data = child(invoice, "InvoiceIssueData")
    totals = child(invoice, "InvoiceTotals")
    items = child(invoice, "Items")

    document_type_code = text_child(invoice_header, "InvoiceClass")
    normalized_type, title = _document_type(document_type_code)
    invoice_document_type = text_child(invoice_header, "InvoiceDocumentType")

    number = text_child(invoice_header, "InvoiceNumber")
    series = text_child(invoice_header, "InvoiceSeriesCode")
    invoice_number = " ".join(value for value in (series, number) if value) or None

    tax_breakdowns: list[TaxBreakdown] = []
    for tax_container_name in ("TaxesOutputs", "TaxesWithheld"):
        tax_container = child(invoice, tax_container_name)
        for tax in children(tax_container, "Tax"):
            tax_breakdowns.append(
                TaxBreakdown(
                    category=text_child(tax, "TaxTypeCode"),
                    tax_rate=decimal_or_none(text_child(tax, "TaxRate")),
                    taxable_amount=decimal_or_none(
                        text_child(child(tax, "TaxableBase"), "TotalAmount")
                    ),
                    tax_amount=decimal_or_none(text_child(tax, "TaxAmount")),
                )
            )

    # TaxableBase has a nested TotalAmount in the official Facturae model.
    for tax in children(child(invoice, "TaxesOutputs"), "Tax"):
        taxable = child(tax, "TaxableBase")
        if tax_breakdowns:
            for breakdown in tax_breakdowns:
                if breakdown.category == text_child(tax, "TaxTypeCode"):
                    breakdown.taxable_amount = decimal_or_none(text_child(taxable, "TotalAmount"))
                    break

    lines: list[InvoiceLine] = []
    for line in children(items, "InvoiceLine"):
        gross_amount = decimal_or_none(text_child(line, "GrossAmount"))
        total_cost = decimal_or_none(text_child(line, "TotalCost"))
        tax = child(child(line, "TaxesOutputs"), "Tax")
        discounts = sum(
            (
                decimal_or_none(text_child(discount, "DiscountAmount")) or 0
                for discount in children(child(line, "DiscountsAndRebates"), "Discount")
            ),
            start=0,
        )
        lines.append(
            InvoiceLine(
                position=str(len(lines) + 1),
                description=text_child(line, "ItemDescription") or "",
                quantity=text_child(line, "Quantity"),
                unit=text_child(line, "UnitOfMeasure"),
                unit_price=decimal_or_none(text_child(line, "UnitPriceWithoutTax")),
                net_amount=total_cost or gross_amount,
                tax_rate=decimal_or_none(text_child(tax, "TaxRate")),
                tax_amount=decimal_or_none(text_child(tax, "TaxAmount")),
                gross_amount=gross_amount,
                discount_amount=discounts if discounts else None,
                preceding_document_id=text_child(line, "ReceiverTransactionReference"),
                preceding_document_line_id=text_child(line, "FileReference"),
            )
        )

    payments: list[Payment] = []
    for installment in children(child(invoice, "PaymentDetails"), "Installment"):
        account = child(installment, "AccountToBeCredited")
        payments.append(
            Payment(
                iban=text_child(account, "IBAN"),
                bic=text_child(account, "BIC"),
                method_code=text_child(installment, "PaymentMeans"),
                amount=decimal_or_none(text_child(installment, "InstallmentAmount")),
                due_date=text_child(installment, "InstallmentDueDate"),
            )
        )
    payment = payments[0] if payments else Payment()

    references: list[DocumentReference] = []
    corrective = child(invoice_header, "Corrective")
    if corrective is not None:
        corrected_number = text_child(corrective, "InvoiceNumber")
        corrected_series = text_child(corrective, "InvoiceSeriesCode")
        identifier = " ".join(
            value for value in (corrected_series, corrected_number) if value
        ) or text_child(corrective, "RelatedInvoice")
        if identifier:
            references.append(
                DocumentReference(
                    identifier=identifier,
                    reference_type="correction",
                    issue_date=text_child(corrective, "IssueDate"),
                    document_type_code=document_type_code,
                    description=text_child(corrective, "ReasonDescription"),
                    source_path=corrective.getroottree().getpath(corrective),
                    source_data=xml_value(corrective),
                    source_identifiers={
                        name: value
                        for name, value in (
                            ("reason_code", text_child(corrective, "ReasonCode")),
                            ("correction_method", text_child(corrective, "CorrectionMethod")),
                        )
                        if value
                    },
                )
            )

    unmapped: list[UnmappedField] = []
    _append_unmapped(unmapped, root)

    period = child(issue_data, "InvoicingPeriod")
    correction_period = None
    if period is not None:
        start = text_child(period, "StartDate")
        end = text_child(period, "EndDate")
        if start or end:
            correction_period = " / ".join(value for value in (start, end) if value)

    return InvoiceModel(
        document_title=title,
        invoice_number=invoice_number,
        invoice_type=invoice_document_type,
        document_type=normalized_type,
        source_document_type_code=document_type_code,
        source_document_type_description=text_child(invoice_header, "InvoiceClass"),
        correction_reason=text_child(corrective, "ReasonCode")
        or text_child(corrective, "ReasonDescription"),
        correction_type_code=text_child(corrective, "CorrectionMethod"),
        correction_period=correction_period,
        corrected_invoice_number=(
            text_child(corrective, "InvoiceNumber") if corrective is not None else None
        ),
        issue_date=text_child(issue_data, "IssueDate"),
        due_date=payment.due_date,
        currency=text_child(issue_data, "InvoiceCurrencyCode"),
        seller=seller,
        buyer=buyer,
        lines=lines,
        taxes=tax_breakdowns,
        totals=MonetaryTotals(
            net_amount=decimal_or_none(text_child(totals, "TotalGrossAmountBeforeTaxes")),
            tax_amount=decimal_or_none(text_child(totals, "TotalTaxOutputs")),
            gross_amount=decimal_or_none(text_child(totals, "TotalGrossAmount")),
            amount_due=decimal_or_none(text_child(totals, "TotalOutstandingAmount")),
        ),
        payment=payment,
        payments=payments,
        notes=[
            value
            for node in children(child(invoice, "LegalLiterals"), "LegalReference")
            if (value := node_text(node)) is not None
        ],
        document_references=references,
        preceding_invoice_references=[
            reference for reference in references
            if reference.reference_type in {"correction", "preceding_invoice"}
        ],
        unmapped_fields=unmapped,
    )
