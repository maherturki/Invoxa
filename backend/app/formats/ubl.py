from decimal import Decimal

from lxml import etree

from app.formats.base import decimal_or_none, local_xpath
from app.normalization.invoice_model import (
    InvoiceLine,
    InvoiceModel,
    MonetaryTotals,
    Party,
    Payment,
    TaxBreakdown,
)


def parse_ubl(root: etree._Element) -> InvoiceModel:
    def text(name: str) -> str | None:
        nodes = local_xpath(root, name)
        return nodes[0].text.strip() if nodes and nodes[0].text else None

    seller = Party(
        name=text("RegistrationName") or text("Name"),
        address_lines=[
            n.text.strip()
            for n in local_xpath(root, "PostalAddress")
            for n in n.xpath(
                ".//*[local-name()='StreetName' or local-name()='CityName' or local-name()='PostalZone']"
            )
            if n.text
        ],
        tax_id=text("CompanyID"),
        vat_id=text("CompanyID"),
    )
    buyer_nodes = local_xpath(root, "AccountingCustomerParty")
    buyer_name = (
        buyer_nodes[0]
        .xpath(
            ".//*[local-name()='RegistrationName' or local-name()='Name']",
            smart_strings=False,
        )[0]
        .text
        if buyer_nodes
        and buyer_nodes[0].xpath(
            ".//*[local-name()='RegistrationName' or local-name()='Name']"
        )
        else None
    )
    buyer_tax = (
        buyer_nodes[0]
        .xpath(".//*[local-name()='CompanyID']", smart_strings=False)[0]
        .text
        if buyer_nodes and buyer_nodes[0].xpath(".//*[local-name()='CompanyID']")
        else None
    )

    lines: list[InvoiceLine] = []
    for position, node in enumerate(local_xpath(root, "InvoiceLine"), start=1):

        def line_text(name: str, source=node) -> str | None:
            found = source.xpath(f".//*[local-name()='{name}']")
            return found[0].text.strip() if found and found[0].text else None

        lines.append(
            InvoiceLine(
                position=str(position),
                description=line_text("Description") or line_text("Name") or "",
                quantity=line_text("InvoicedQuantity"),
                unit=line_text("InvoicedQuantity"),
                unit_price=decimal_or_none(line_text("PriceAmount")),
                net_amount=decimal_or_none(line_text("LineExtensionAmount")),
                tax_rate=decimal_or_none(line_text("Percent")),
                tax_amount=decimal_or_none(line_text("TaxAmount")),
            )
        )

    taxes: list[TaxBreakdown] = []
    for node in local_xpath(root, "TaxSubtotal"):

        def tax_text(name: str, source=node) -> str | None:
            found = source.xpath(f".//*[local-name()='{name}']")
            return found[0].text.strip() if found and found[0].text else None

        taxes.append(
            TaxBreakdown(
                category=tax_text("TaxCategoryCode"),
                tax_rate=decimal_or_none(tax_text("Percent")),
                taxable_amount=decimal_or_none(tax_text("TaxableAmount")),
                tax_amount=decimal_or_none(tax_text("TaxAmount")),
            )
        )

    def monetary(name: str) -> Decimal | None:
        return decimal_or_none(text(name))

    return InvoiceModel(
        document_title=text("DocumentTypeCode") or "Invoice",
        invoice_number=text("ID"),
        issue_date=text("IssueDate"),
        due_date=text("DueDate"),
        currency=text("DocumentCurrencyCode"),
        purchase_order=text("ID") if text("OrderReference") else None,
        contract_reference=text("ContractID"),
        seller=seller,
        buyer=Party(name=buyer_name, vat_id=buyer_tax, tax_id=buyer_tax),
        lines=lines,
        taxes=taxes,
        totals=MonetaryTotals(
            net_amount=monetary("TaxExclusiveAmount"),
            tax_amount=monetary("TaxAmount"),
            gross_amount=monetary("TaxInclusiveAmount"),
            amount_due=monetary("PayableAmount"),
        ),
        payment=Payment(
            iban=text("IBAN"),
            bic=None,
            reference=text("PaymentReference"),
            terms=text("PaymentTerms"),
        ),
        notes=[
            n.text.strip()
            for n in local_xpath(root, "Note")
            if n.text and n.text.strip()
        ],
        references=[
            n.text.strip()
            for n in local_xpath(root, "InvoiceDocumentReference")
            if n.text
        ],
    )
