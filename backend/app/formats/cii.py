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


def parse_cii(root: etree._Element) -> InvoiceModel:
    def text(name: str) -> str | None:
        nodes = local_xpath(root, name)
        return nodes[0].text.strip() if nodes and nodes[0].text else None

    seller_name = text("Name")
    buyer_nodes = local_xpath(root, "BuyerTradeParty")
    buyer_name = (
        buyer_nodes[0].xpath(".//*[local-name()='Name']", smart_strings=False)[0].text
        if buyer_nodes and buyer_nodes[0].xpath(".//*[local-name()='Name']")
        else None
    )

    lines: list[InvoiceLine] = []
    for position, node in enumerate(
        local_xpath(root, "IncludedSupplyChainTradeLineItem"), start=1
    ):

        def line_text(name: str, source=node) -> str | None:
            found = source.xpath(f".//*[local-name()='{name}']")
            return found[0].text.strip() if found and found[0].text else None

        lines.append(
            InvoiceLine(
                position=position if isinstance(position, str) else str(position),
                description=line_text("Name") or line_text("Description") or "",
                quantity=line_text("BilledQuantity"),
                unit=line_text("BilledQuantity"),
                unit_price=decimal_or_none(line_text("ChargeAmount")),
                net_amount=decimal_or_none(line_text("LineTotalAmount")),
                tax_rate=decimal_or_none(line_text("Rate")),
                tax_amount=None,
            )
        )

    taxes: list[TaxBreakdown] = []
    for node in local_xpath(root, "ApplicableTradeTax"):

        def tax_text(name: str, source=node) -> str | None:
            found = source.xpath(f".//*[local-name()='{name}']")
            return found[0].text.strip() if found and found[0].text else None

        taxes.append(
            TaxBreakdown(
                category=tax_text("CategoryCode"),
                tax_rate=decimal_or_none(tax_text("RateApplicablePercent")),
                taxable_amount=decimal_or_none(tax_text("BasisAmount")),
                tax_amount=decimal_or_none(tax_text("CalculatedAmount")),
            )
        )

    return InvoiceModel(
        document_title="Invoice",
        invoice_number=text("ID"),
        issue_date=text("DateTimeString"),
        due_date=None,
        currency=text("InvoiceCurrencyCode"),
        purchase_order=text("BuyerOrderReferencedDocument"),
        contract_reference=text("ContractReferencedDocument"),
        seller=Party(name=seller_name),
        buyer=Party(name=buyer_name),
        lines=lines,
        taxes=taxes,
        totals=MonetaryTotals(
            net_amount=decimal_or_none(text("TaxBasisTotalAmount")),
            tax_amount=decimal_or_none(text("TaxTotalAmount")),
            gross_amount=decimal_or_none(text("GrandTotalAmount")),
            amount_due=decimal_or_none(text("DuePayableAmount")),
        ),
        payment=Payment(reference=text("PaymentReference")),
        notes=[
            n.text.strip()
            for n in local_xpath(root, "Content")
            if n.text and n.text.strip()
        ],
    )
