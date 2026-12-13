from lxml import etree

from app.formats.base import (
    child,
    children,
    decimal_or_none,
    xml_value,
)
from app.normalization.invoice_model import (
    InvoiceLine,
    InvoiceModel,
    MonetaryTotals,
    Party,
    Payment,
    TaxBreakdown,
    UnmappedField,
)


def _text(parent: etree._Element | None, *names: str) -> str | None:
    current = parent
    for name in names:
        current = child(current, name)
        if current is None:
            return None
    if current is not None and current.text:
        value = current.text.strip()
        return value or None
    return None


def _party(root: etree._Element | None, party_name: str) -> Party:
    container = child(root, party_name)
    if container is None:
        return Party()
    address = child(container, "PostalAddressDetails") or child(container, "SellerPostalAddressDetails")
    name = _text(container, "SellerOrganisationName") or _text(
        container, "BuyerOrganisationName"
    )
    if name is None:
        name = _text(container, "OrganisationName")
    tax_id = _text(container, "SellerVatRegistrationNumber") or _text(
        container, "BuyerVatRegistrationNumber"
    )
    address_lines = [
        value
        for value in (
            _text(address, "SellerStreetName") or _text(address, "BuyerStreetName"),
            _text(address, "SellerTownName") or _text(address, "BuyerTownName"),
            _text(address, "SellerPostCodeIdentifier") or _text(address, "BuyerPostCodeIdentifier"),
            _text(address, "CountryCode"),
        )
        if value
    ]
    return Party(
        name=name,
        address_lines=address_lines,
        vat_id=tax_id,
        country_code=_text(address, "CountryCode"),
    )


def parse_finvoice(root: etree._Element) -> InvoiceModel:
    root_name = etree.QName(root).localname
    if root_name not in {"Finvoice", "TEAPPSXML"}:
        raise ValueError("Only Finvoice and TEAPPSXML invoice roots are supported.")

    invoice_details = child(root, "InvoiceDetails")
    seller = _party(root, "SellerPartyDetails")
    buyer = _party(root, "BuyerPartyDetails")

    invoice_number = _text(invoice_details, "InvoiceNumber") or _text(
        invoice_details, "DocumentNumber"
    )
    issue_date = _text(invoice_details, "InvoiceDate") or _text(
        invoice_details, "DocumentDate"
    )
    due_date = _text(invoice_details, "InvoiceDueDate")
    currency = _text(invoice_details, "InvoiceCurrencyCode") or _text(
        root, "InvoiceDetails", "InvoiceCurrencyCode"
    )

    lines: list[InvoiceLine] = []
    for row in children(root, "InvoiceRow"):
        if child(row, "InvoiceRow") is not None:
            continue
        description = _text(row, "ArticleName") or _text(row, "RowText")
        quantity = _text(row, "InvoicedQuantity") or _text(row, "Quantity")
        unit = _text(row, "UnitCode")
        unit_price = decimal_or_none(
            _text(row, "UnitPriceAmount") or _text(row, "UnitPrice")
        )
        net_amount = decimal_or_none(
            _text(row, "RowVatExcludedAmount") or _text(row, "RowAmount")
        )
        tax_rate = decimal_or_none(_text(row, "RowVatRatePercent"))
        lines.append(
            InvoiceLine(
                position=_text(row, "RowIdentifier"),
                description=description or "Unspecified line item",
                quantity=quantity,
                unit=unit,
                unit_price=unit_price,
                net_amount=net_amount,
                tax_rate=tax_rate,
            )
        )

    taxes: list[TaxBreakdown] = []
    for subtotal in children(root, "VatSpecificationDetails"):
        taxable = decimal_or_none(_text(subtotal, "VatBaseAmount"))
        tax_amount = decimal_or_none(_text(subtotal, "VatAmount"))
        tax_rate = decimal_or_none(_text(subtotal, "VatRatePercent"))
        taxes.append(
            TaxBreakdown(
                tax_rate=tax_rate,
                taxable_amount=taxable,
                tax_amount=tax_amount,
            )
        )

    totals = child(root, "InvoiceTotals")
    monetary = MonetaryTotals(
        net_amount=decimal_or_none(
            _text(totals, "InvoiceTotalVatExcludedAmount")
            or _text(totals, "TotalVatExcludedAmount")
        ),
        tax_amount=decimal_or_none(
            _text(totals, "InvoiceTotalVatAmount")
            or _text(totals, "TotalVatAmount")
        ),
        gross_amount=decimal_or_none(
            _text(totals, "InvoiceTotalVatIncludedAmount")
            or _text(totals, "InvoiceTotalAmount")
        ),
        amount_due=decimal_or_none(
            _text(totals, "InvoiceTotalVatIncludedAmount")
            or _text(totals, "InvoiceTotalAmount")
        ),
    )

    payments: list[Payment] = []
    for account in children(root, "PaymentDetails"):
        payments.append(
            Payment(
                iban=_text(account, "PaymentAccountIdentifier"),
                bic=_text(account, "BicIdentifier"),
                reference=_text(account, "PaymentReferenceIdentifier"),
                terms=_text(account, "PaymentTermsFreeText"),
                due_date=due_date,
            )
        )

    unmapped: list[UnmappedField] = []
    mapped_names = {
        "SellerPartyDetails",
        "BuyerPartyDetails",
        "InvoiceDetails",
        "InvoiceRow",
        "InvoiceTotals",
        "PaymentDetails",
        "VatSpecificationDetails",
        "MessageDetails",
    }
    for node in root:
        if isinstance(node.tag, str) and etree.QName(node).localname not in mapped_names:
            unmapped.append(
                UnmappedField(
                    label=etree.QName(node).localname,
                    value=xml_value(node),
                    source_path=node.getroottree().getpath(node),
                )
            )

    return InvoiceModel(
        invoice_number=invoice_number,
        document_type=("credit_note" if root_name == "TEAPPSXML" and _text(invoice_details, "InvoiceTypeCode") == "381" else "invoice"),
        source_document_type_code=_text(invoice_details, "InvoiceTypeCode"),
        issue_date=issue_date,
        due_date=due_date,
        currency=currency,
        seller=seller,
        buyer=buyer,
        lines=lines,
        taxes=taxes,
        totals=monetary,
        payments=payments,
        payment=(payments[0] if payments else Payment()),
        unmapped_fields=unmapped,
    )
