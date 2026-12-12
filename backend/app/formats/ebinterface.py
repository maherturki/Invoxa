from lxml import etree

from app.formats.base import (
    append_unmapped,
    attribute,
    child,
    children,
    decimal_or_none,
    ebinterface_document_type,
    node_text,
    text_child,
    text_path,
    xml_value,
)
from app.normalization.invoice_model import (
    DocumentReference,
    InvoiceAdjustment,
    InvoiceLine,
    InvoiceModel,
    MonetaryTotals,
    Party,
    Payment,
    TaxBreakdown,
    UnmappedField,
)

EBINTERFACE_61_NAMESPACE = "http://www.ebinterface.at/schema/6p1/"


def _party(container: etree._Element | None) -> Party:
    if container is None:
        return Party()
    address = child(container, "Address")
    country = child(address, "Country")
    contact = child(container, "Contact")
    return Party(
        name=text_child(address, "Name"),
        address_lines=[
            value
            for value in (
                text_child(address, "Street"),
                text_child(address, "POBox"),
                text_child(address, "Town"),
                text_child(address, "ZIP"),
            )
            if value
        ],
        tax_id=text_child(container, "VATIdentificationNumber"),
        vat_id=text_child(container, "VATIdentificationNumber"),
        email=text_child(address, "Email") or text_child(contact, "Email"),
        phone=text_child(address, "Phone") or text_child(contact, "Phone"),
        country_code=attribute(country, "CountryCode"),
    )


def _line(
    node: etree._Element,
) -> tuple[InvoiceLine, list[InvoiceAdjustment]]:
    quantity = child(node, "Quantity")
    price = child(node, "UnitPrice")
    tax = child(node, "TaxItem")
    identifiers = [
        f"{attribute(article, 'ArticleNumberType') or 'ID'}:{node_text(article) or ''}"
        for article in children(node, "ArticleNumber")
    ]
    line = InvoiceLine(
        position=text_child(node, "PositionNumber"),
        description=text_child(node, "Description") or "",
        quantity=node_text(quantity),
        unit=attribute(quantity, "Unit"),
        unit_price=decimal_or_none(node_text(price)),
        net_amount=decimal_or_none(text_child(node, "LineItemAmount")),
        tax_rate=decimal_or_none(node_text(child(tax, "TaxPercent"))),
        tax_amount=decimal_or_none(text_child(tax, "TaxAmount")),
        product_identifiers=identifiers,
    )
    adjustments: list[InvoiceAdjustment] = []
    reduction_and_surcharge = child(node, "ReductionAndSurchargeListLineItemDetails")
    for kind, element_name in (
        ("discount", "ReductionListLineItem"),
        ("charge", "SurchargeListLineItem"),
    ):
        for adjustment in children(reduction_and_surcharge, element_name):
            adjustments.append(
                InvoiceAdjustment(
                    kind=kind,
                    reason=text_child(adjustment, "Comment"),
                    amount=decimal_or_none(text_child(adjustment, "Amount")),
                    tax_rate=None,
                )
            )
    return line, adjustments


def parse_ebinterface(root: etree._Element) -> InvoiceModel:
    if etree.QName(root).localname != "Invoice":
        raise ValueError("The ebInterface document root must be Invoice.")
    namespace = etree.QName(root).namespace or ""
    if namespace != EBINTERFACE_61_NAMESPACE:
        raise ValueError("Only ebInterface 6.1 is supported.")

    details = child(root, "Details")
    line_nodes = [
        line
        for item_list in children(details, "ItemList")
        for line in children(item_list, "ListLineItem")
    ]
    lines: list[InvoiceLine] = []
    adjustments: list[InvoiceAdjustment] = []
    for node in line_nodes:
        line, line_adjustments = _line(node)
        lines.append(line)
        adjustments.extend(line_adjustments)

    root_adjustments = child(root, "ReductionAndSurchargeDetails")
    for kind, element_name in (("discount", "Reduction"), ("charge", "Surcharge")):
        for adjustment in children(root_adjustments, element_name):
            adjustments.append(
                InvoiceAdjustment(
                    kind=kind,
                    reason=text_child(adjustment, "Comment"),
                    amount=decimal_or_none(text_child(adjustment, "Amount")),
                    tax_rate=decimal_or_none(
                        text_child(child(adjustment, "TaxItem"), "TaxPercent")
                    ),
                )
            )

    taxes: list[TaxBreakdown] = []
    tax_container = child(root, "Tax")
    for tax in children(tax_container, "TaxItem"):
        tax_percent = child(tax, "TaxPercent")
        taxes.append(
            TaxBreakdown(
                category=attribute(tax_percent, "TaxCategoryCode"),
                tax_rate=decimal_or_none(node_text(tax_percent)),
                taxable_amount=decimal_or_none(text_child(tax, "TaxableAmount")),
                tax_amount=decimal_or_none(text_child(tax, "TaxAmount")),
            )
        )

    payment_method = child(root, "PaymentMethod")
    transaction = child(payment_method, "UniversalBankTransaction")
    payment_reference = text_child(transaction, "PaymentReference")
    payments = [
        Payment(
            iban=text_child(account, "IBAN"),
            bic=text_child(account, "BIC"),
            reference=payment_reference,
            terms=text_child(payment_method, "Comment"),
        )
        for account in children(transaction, "BeneficiaryAccount")
    ]
    if not payments and (payment_reference or text_child(payment_method, "Comment")):
        payments.append(
            Payment(
                reference=payment_reference,
                terms=text_child(payment_method, "Comment"),
            )
        )

    notes = [
        value
        for value in (
            text_child(details, "HeaderDescription"),
            text_child(details, "FooterDescription"),
        )
        if value
    ]
    for item_list in children(details, "ItemList"):
        notes.extend(
            value
            for value in (
                text_child(item_list, "HeaderDescription"),
                text_child(item_list, "FooterDescription"),
            )
            if value
        )

    references = [
        value
        for related in (
            *children(root, "RelatedDocument"),
            *children(root, "CancelledOriginalDocument"),
        )
        if (value := text_child(related, "InvoiceNumber")) is not None
    ]
    document_references: list[DocumentReference] = []
    preceding_invoice_references: list[DocumentReference] = []
    for related in children(root, "RelatedDocument"):
        identifier = text_child(related, "InvoiceNumber")
        if identifier:
            reference = DocumentReference(
                identifier=identifier,
                reference_type="preceding_invoice",
                issue_date=text_child(related, "InvoiceDate"),
                source_path=related.getroottree().getpath(related),
                source_data=xml_value(related),
            )
            document_references.append(reference)
            preceding_invoice_references.append(reference)
    cancelled_documents = children(root, "CancelledOriginalDocument")
    for related in cancelled_documents:
        identifier = text_child(related, "InvoiceNumber")
        if identifier:
            reference = DocumentReference(
                identifier=identifier,
                reference_type="correction",
                issue_date=text_child(related, "InvoiceDate"),
                source_path=related.getroottree().getpath(related),
                source_data=xml_value(related),
            )
            document_references.append(reference)
            preceding_invoice_references.append(reference)
    unmapped_fields: list[UnmappedField] = []
    generating_system = attribute(root, "GeneratingSystem")
    document_language = attribute(root, "Language")
    for label, value in (
        ("GeneratingSystem", generating_system),
        ("Language", document_language),
        ("PrepaidAmount", text_child(root, "PrepaidAmount")),
    ):
        if value is not None:
            unmapped_fields.append(
                UnmappedField(
                    label=label,
                    value=value,
                    source_path=root.getroottree().getpath(root),
                )
            )
    append_unmapped(
        unmapped_fields,
        root,
        (
            "AdditionalInformation",
            "Delivery",
            "OrderingParty",
            "InvoiceRecipient",
            "RelatedDocument",
            "CancelledOriginalDocument",
        ),
    )
    biller = child(root, "Biller")
    append_unmapped(
        unmapped_fields,
        biller,
        ("FurtherIdentification", "AddressIdentifier", "Contact", "OrderReference"),
    )
    for line in line_nodes:
        price = child(line, "UnitPrice")
        if attribute(price, "BaseQuantity") is not None:
            unmapped_fields.append(
                UnmappedField(
                    label="UnitPrice.BaseQuantity",
                    value=xml_value(price),
                    source_path=price.getroottree().getpath(price),
                )
            )
    for line in line_nodes:
        for name in (
            "AdditionalInformation",
            "Delivery",
            "BillersOrderReference",
            "InvoiceRecipientsOrderReference",
        ):
            append_unmapped(unmapped_fields, line, (name,))
        append_unmapped(unmapped_fields, line, ("TaxItem",))
    for account in children(transaction, "BeneficiaryAccount"):
        append_unmapped(
            unmapped_fields,
            account,
            ("BankName", "BankCode", "BankAccountNr", "BankAccountOwner"),
        )
    consolidator_payable = attribute(transaction, "ConsolidatorPayable")
    if consolidator_payable is not None and transaction is not None:
        unmapped_fields.append(
            UnmappedField(
                label="ConsolidatorPayable",
                value=consolidator_payable,
                source_path=transaction.getroottree().getpath(transaction),
            )
        )
    tax = child(root, "Tax")
    append_unmapped(unmapped_fields, tax, ("OtherTax",))
    adjustments_node = child(root, "ReductionAndSurchargeDetails")
    append_unmapped(unmapped_fields, adjustments_node, ("OtherVATableTax",))
    for tax_item in children(tax, "TaxItem"):
        append_unmapped(unmapped_fields, tax_item, ("Comment",))

    source_type_code = attribute(root, "DocumentType")
    return InvoiceModel(
        document_title=attribute(root, "DocumentTitle") or "Invoice",
        invoice_number=text_child(root, "InvoiceNumber"),
        invoice_type=source_type_code,
        document_type=(
            "cancellation"
            if cancelled_documents
            else ebinterface_document_type(source_type_code)
        ),
        source_document_type_code=source_type_code,
        issue_date=text_child(root, "InvoiceDate"),
        currency=attribute(root, "InvoiceCurrency"),
        purchase_order=text_path(root, "Biller", "OrderReference", "OrderID"),
        seller=_party(child(root, "Biller")),
        buyer=_party(child(root, "InvoiceRecipient")),
        lines=lines,
        adjustments=adjustments,
        taxes=taxes,
        totals=MonetaryTotals(
            gross_amount=decimal_or_none(text_child(root, "TotalGrossAmount")),
            amount_due=decimal_or_none(text_child(root, "PayableAmount")),
        ),
        payment=payments[0] if payments else Payment(),
        payments=payments,
        notes=notes,
        references=references,
        document_references=document_references,
        preceding_invoice_references=preceding_invoice_references,
        unmapped_fields=unmapped_fields,
    )
