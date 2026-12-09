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


def parse_fatturapa(root: etree._Element) -> InvoiceModel:
    def text(name: str) -> str | None:
        nodes = local_xpath(root, name)
        return nodes[0].text.strip() if nodes and nodes[0].text else None

    lines: list[InvoiceLine] = []
    for position, node in enumerate(local_xpath(root, "DettaglioLinee"), start=1):

        def line_text(name: str, source=node) -> str | None:
            found = source.xpath(f".//*[local-name()='{name}']")
            return found[0].text.strip() if found and found[0].text else None

        lines.append(
            InvoiceLine(
                position=str(position),
                description=line_text("Descrizione") or "",
                quantity=decimal_or_none(line_text("Quantita")).__str__()
                if decimal_or_none(line_text("Quantita")) is not None
                else None,
                unit=line_text("UnitaMisura"),
                unit_price=decimal_or_none(line_text("PrezzoUnitario")),
                net_amount=decimal_or_none(line_text("PrezzoTotale")),
                tax_rate=decimal_or_none(line_text("AliquotaIVA")),
            )
        )

    taxes: list[TaxBreakdown] = []
    for node in local_xpath(root, "DatiRiepilogo"):

        def tax_text(name: str, source=node) -> str | None:
            found = source.xpath(f".//*[local-name()='{name}']")
            return found[0].text.strip() if found and found[0].text else None

        taxes.append(
            TaxBreakdown(
                category=tax_text("Natura"),
                tax_rate=decimal_or_none(tax_text("AliquotaIVA")),
                taxable_amount=decimal_or_none(tax_text("ImponibileImporto")),
                tax_amount=decimal_or_none(tax_text("Imposta")),
            )
        )

    return InvoiceModel(
        document_title="Invoice",
        invoice_number=text("Numero"),
        invoice_type=text("TipoDocumento"),
        issue_date=text("Data"),
        due_date=text("DataScadenza"),
        currency=text("Divisa"),
        purchase_order=text("CodiceCUP") or text("CodiceCIG"),
        seller=Party(
            name=text("Denominazione") or text("Nome"),
            address_lines=[
                n.text.strip() for n in local_xpath(root, "Indirizzo") if n.text
            ],
            vat_id=text("IdCodice"),
            tax_id=text("CodiceFiscale"),
        ),
        buyer=Party(name=text("Denominazione") or text("Nome")),
        lines=lines,
        taxes=taxes,
        totals=MonetaryTotals(
            net_amount=decimal_or_none(text("TotaleImponibile")),
            tax_amount=decimal_or_none(text("TotaleImposta")),
            gross_amount=decimal_or_none(text("ImportoTotaleDocumento")),
            amount_due=decimal_or_none(text("ImportoTotaleDocumento")),
        ),
        payment=Payment(
            iban=text("IBAN"),
            bic=text("BIC"),
            reference=text("IBAN"),
        ),
        notes=[n.text.strip() for n in local_xpath(root, "Causale") if n.text],
    )
