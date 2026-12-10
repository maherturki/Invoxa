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
)
from app.normalization.invoice_model import (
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


def _party(container: etree._Element | None) -> Party:
    party = child(container, "Party")
    if party is None:
        return Party()

    postal = child(party, "PostalAddress")
    address_lines = [
        value
        for value in (
            text_child(postal, "StreetName"),
            text_child(postal, "AdditionalStreetName"),
            text_child(postal, "BuildingNumber"),
            text_child(postal, "CityName"),
            text_child(postal, "PostalZone"),
            text_child(postal, "CountrySubentity"),
        )
        if value
    ]
    country = child(postal, "Country")
    contact = child(party, "Contact")
    legal = child(party, "PartyLegalEntity")
    party_name = child(party, "PartyName")
    tax_scheme = child(party, "PartyTaxScheme")
    tax_id = text_path(party, "PartyIdentification", "ID")

    return Party(
        name=(text_child(legal, "RegistrationName") or text_child(party_name, "Name")),
        address_lines=address_lines,
        tax_id=tax_id,
        vat_id=text_child(tax_scheme, "CompanyID"),
        email=text_child(contact, "ElectronicMail"),
        phone=text_child(contact, "Telephone"),
        country_code=text_path(country, "IdentificationCode"),
    )


def _line(node: etree._Element, quantity_name: str) -> InvoiceLine:
    item = child(node, "Item")
    quantity_node = child(node, quantity_name)
    price = child(node, "Price")
    line_total = child(node, "LineExtensionAmount")
    tax_total = child(node, "TaxTotal")
    tax_amount = child(tax_total, "TaxAmount")
    tax_category = child(item, "ClassifiedTaxCategory")

    identifiers = [
        value
        for value in (
            text_path(item, "SellersItemIdentification", "ID"),
            text_path(item, "BuyersItemIdentification", "ID"),
            text_path(item, "StandardItemIdentification", "ID"),
        )
        if value
    ]
    return InvoiceLine(
        position=text_child(node, "ID"),
        description=(text_child(item, "Description") or text_path(item, "Name") or ""),
        quantity=node_text(quantity_node),
        unit=attribute(quantity_node, "unitCode"),
        unit_price=decimal_or_none(text_path(price, "PriceAmount")),
        net_amount=decimal_or_none(node_text(line_total)),
        tax_rate=decimal_or_none(text_child(tax_category, "Percent")),
        tax_amount=decimal_or_none(node_text(tax_amount)),
        product_identifiers=identifiers,
    )


def parse_ubl(root: etree._Element) -> InvoiceModel:
    root_name = etree.QName(root).localname
    is_credit_note = root_name == "CreditNote"
    line_name = "CreditNoteLine" if is_credit_note else "InvoiceLine"
    quantity_name = "CreditedQuantity" if is_credit_note else "InvoicedQuantity"

    supplier = _party(child(root, "AccountingSupplierParty"))
    customer = _party(child(root, "AccountingCustomerParty"))
    lines = [_line(node, quantity_name) for node in children(root, line_name)]

    taxes: list[TaxBreakdown] = []
    for tax_total in children(root, "TaxTotal"):
        for subtotal in children(tax_total, "TaxSubtotal"):
            category = child(subtotal, "TaxCategory")
            taxes.append(
                TaxBreakdown(
                    category=text_child(category, "ID"),
                    tax_rate=decimal_or_none(text_child(category, "Percent")),
                    taxable_amount=decimal_or_none(
                        text_child(subtotal, "TaxableAmount")
                    ),
                    tax_amount=decimal_or_none(text_child(subtotal, "TaxAmount")),
                )
            )

    payments: list[Payment] = []
    for means in children(root, "PaymentMeans"):
        account = child(means, "PayeeFinancialAccount")
        branch = child(account, "FinancialInstitutionBranch")
        payments.append(
            Payment(
                iban=text_child(account, "ID"),
                bic=text_child(branch, "ID"),
                reference=text_child(means, "PaymentID"),
                terms=text_child(means, "PaymentMeansCode"),
            )
        )
    for terms in children(root, "PaymentTerms"):
        note = text_child(terms, "Note")
        if note:
            payments.append(Payment(terms=note))

    totals = child(root, "LegalMonetaryTotal")
    adjustments = [
        InvoiceAdjustment(
            kind=(
                "charge"
                if (text_child(node, "ChargeIndicator") or "").lower() == "true"
                else "discount"
            ),
            reason=text_child(node, "AllowanceChargeReason"),
            amount=decimal_or_none(text_child(node, "Amount")),
            tax_rate=decimal_or_none(text_path(node, "TaxCategory", "Percent")),
        )
        for node in children(root, "AllowanceCharge")
    ]

    supporting_documents: list[SupportingDocument] = []
    references: list[str] = []
    for name in (
        "AdditionalDocumentReference",
        "ContractDocumentReference",
        "OriginatorDocumentReference",
    ):
        for node in children(root, name):
            identifier = text_child(node, "ID")
            description = text_child(node, "DocumentDescription")
            if name == "AdditionalDocumentReference":
                supporting_documents.append(
                    SupportingDocument(
                        identifier=identifier,
                        description=description,
                    )
                )
            elif identifier:
                references.append(identifier)

    unmapped_fields: list[UnmappedField] = []
    append_unmapped(unmapped_fields, root, ("UBLExtensions",))
    for line in children(root, line_name):
        item = child(line, "Item")
        append_unmapped(unmapped_fields, item, ("AdditionalItemProperty",))

    payment = payments[0] if payments else Payment()
    document_currency = text_child(root, "DocumentCurrencyCode")
    total_tax_values = [
        child(tax_total, "TaxAmount") for tax_total in children(root, "TaxTotal")
    ]
    selected_tax_total = next(
        (
            node
            for node in total_tax_values
            if attribute(node, "currencyID") == document_currency
        ),
        total_tax_values[0] if total_tax_values else None,
    )
    return InvoiceModel(
        document_title="Credit note" if is_credit_note else "Invoice",
        invoice_number=text_child(root, "ID"),
        invoice_type=text_child(root, "InvoiceTypeCode")
        or text_child(root, "CreditNoteTypeCode"),
        issue_date=text_child(root, "IssueDate"),
        due_date=text_child(root, "DueDate"),
        currency=text_child(root, "DocumentCurrencyCode"),
        purchase_order=text_path(root, "OrderReference", "ID"),
        contract_reference=text_path(root, "ContractDocumentReference", "ID"),
        seller=supplier,
        buyer=customer,
        lines=lines,
        adjustments=adjustments,
        taxes=taxes,
        totals=MonetaryTotals(
            net_amount=decimal_or_none(text_child(totals, "TaxExclusiveAmount")),
            tax_amount=decimal_or_none(node_text(selected_tax_total)),
            gross_amount=decimal_or_none(text_child(totals, "TaxInclusiveAmount")),
            amount_due=decimal_or_none(text_child(totals, "PayableAmount")),
        ),
        payment=payment,
        payments=payments,
        notes=[
            value
            for note in children(root, "Note")
            if (value := node_text(note)) is not None
        ],
        references=references,
        supporting_documents=supporting_documents,
        unmapped_fields=unmapped_fields,
    )
