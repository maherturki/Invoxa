from lxml import etree

from app.formats.base import (
    append_unmapped,
    child,
    children,
    decimal_or_none,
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


def _party(container: etree._Element | None) -> Party:
    if container is None:
        return Party()
    party = child(container, "Party")
    identification = child(party, "PartyIdentification")
    name = text_child(child(party, "PartyName"), "Name")
    address = child(party, "PostalAddress")
    country = child(address, "Country")
    tax = child(party, "PartyTaxScheme")
    tax_scheme = text_child(tax, "TaxScheme")
    return Party(
        name=name,
        address_lines=[
            value
            for value in (
                text_child(address, "StreetName"),
                text_child(address, "BuildingNumber"),
                text_child(address, "CityName"),
                text_child(address, "PostalZone"),
            )
            if value
        ],
        tax_id=text_child(identification, "ID"),
        vat_id=text_child(tax, "CompanyID") if tax_scheme in {"VAT", None} else None,
        country_code=text_child(country, "IdentificationCode"),
    )


def parse_isdoc(root: etree._Element) -> InvoiceModel:
    document_type = text_child(root, "DocumentType")
    normalized_document_type = {
        "1": "invoice",
        "2": "credit_note",
        "3": "debit_note",
        "4": "proforma",
        "5": "advance",
        "6": "credit_note",
        "7": "other",
    }.get((document_type or "").strip(), "unknown")
    invoice_type = {
        "1": "invoice",
        "2": "credit_note",
        "3": "debit_note",
        "4": "proforma_invoice",
        "5": "advance_invoice",
        "6": "credit_note_advance_invoice",
        "7": "simplified_tax_document",
    }.get(document_type or "", document_type)

    preceding_invoice_references: list[DocumentReference] = []
    original_reference_ids: dict[str, str] = {}
    for reference in children(
        child(root, "OriginalDocumentReferences"), "OriginalDocumentReference"
    ):
        identifier = text_child(reference, "ID")
        source_id = reference.get("id")
        if identifier:
            preceding_invoice_references.append(
                DocumentReference(
                    identifier=identifier,
                    reference_type="preceding_invoice",
                    issue_date=text_child(reference, "IssueDate"),
                    source_path=reference.getroottree().getpath(reference),
                    source_data=xml_value(reference),
                )
            )
            if source_id:
                original_reference_ids[source_id] = identifier

    lines: list[InvoiceLine] = []
    unmapped: list[UnmappedField] = []
    for line_node in children(child(root, "InvoiceLines"), "InvoiceLine"):
        item = child(line_node, "Item")
        description = text_child(item, "Description")
        category = child(line_node, "ClassifiedTaxCategory")
        tax_percent = text_child(category, "Percent")
        original_reference = child(line_node, "OriginalDocumentReference")
        original_reference_id = (
            original_reference.get("ref") if original_reference is not None else None
        )
        lines.append(
            InvoiceLine(
                position=text_child(line_node, "ID"),
                preceding_document_id=original_reference_ids.get(
                    original_reference_id or ""
                ),
                preceding_document_line_id=text_child(
                    original_reference, "LineID"
                ),
                description=description or "",
                quantity=text_child(line_node, "InvoicedQuantity"),
                unit=None,
                unit_price=decimal_or_none(text_child(line_node, "UnitPrice")),
                net_amount=decimal_or_none(
                    text_child(line_node, "LineExtensionAmount")
                ),
                tax_rate=decimal_or_none(tax_percent),
                tax_amount=decimal_or_none(
                    text_child(line_node, "LineExtensionTaxAmount")
                ),
                product_identifiers=[
                    value
                    for value in (
                        text_child(
                            child(item, "SellersItemIdentification"),
                            "ID",
                        ),
                        text_child(item, "BuyersItemIdentification"),
                        text_child(item, "CatalogueItemIdentification"),
                    )
                    if value
                ],
            )
        )
        append_unmapped(unmapped, line_node, ("Extensions",))

    tax = child(root, "TaxTotal")
    taxes: list[TaxBreakdown] = []
    if tax is not None:
        for subtotal in children(tax, "TaxSubTotal"):
            tax_category = child(subtotal, "TaxCategory")
            taxes.append(
                TaxBreakdown(
                    category=text_child(tax_category, "Percent"),
                    tax_rate=decimal_or_none(text_child(tax_category, "Percent")),
                    taxable_amount=decimal_or_none(
                        text_child(subtotal, "TaxableAmount")
                    ),
                    tax_amount=decimal_or_none(
                        text_child(subtotal, "TaxAmount")
                    ),
                )
            )

    total = child(root, "LegalMonetaryTotal")
    payment_means = child(root, "PaymentMeans")
    payments: list[Payment] = []
    for payment_node in children(payment_means, "Payment"):
        details = child(payment_node, "Details")
        payments.append(
            Payment(
                iban=None,
                bic=None,
                reference=text_child(details, "DocumentID"),
                terms=text_child(details, "Details"),
            )
        )

    append_unmapped(unmapped, root, ("Extensions", "SupplementsList"))
    unmapped_fields: list[UnmappedField] = unmapped

    return InvoiceModel(
        document_title=invoice_type,
        invoice_number=text_child(root, "ID"),
        invoice_type=invoice_type,
        document_type=normalized_document_type,
        source_document_type_code=document_type,
        issue_date=text_child(root, "IssueDate"),
        due_date=None,
        currency=text_child(root, "LocalCurrencyCode"),
        seller=_party(child(root, "AccountingSupplierParty")),
        buyer=_party(child(root, "AccountingCustomerParty")),
        lines=lines,
        taxes=taxes,
        totals=MonetaryTotals(
            net_amount=decimal_or_none(text_child(total, "TaxExclusiveAmount")),
            tax_amount=decimal_or_none(
                text_child(
                    child(tax, "TaxSubTotal"),
                    "TaxAmount",
                )
            )
            if tax is not None
            else None,
            gross_amount=decimal_or_none(text_child(total, "TaxInclusiveAmount")),
            amount_due=decimal_or_none(text_child(total, "PayableAmount")),
        ),
        payment=payments[0] if payments else Payment(),
        payments=payments,
        preceding_invoice_references=preceding_invoice_references,
        unmapped_fields=unmapped_fields,
    )
