from lxml import etree

from app.formats.base import (
    append_unmapped,
    child,
    children,
    decimal_or_none,
    text_child,
    untdid_document_type,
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


def _component_text(parent: etree._Element | None, name: str) -> str | None:
    node = child(parent, name)
    return node.text.strip() if node is not None and node.text else None


def _party(root: etree._Element, role: str) -> Party:
    for group in children(root, "G_SG2"):
        nad = child(group, "S_NAD")
        if text_child(nad, "D_3035") != role:
            continue
        c082 = child(nad, "C_C082")
        c080 = child(nad, "C_C080")
        c059 = child(nad, "C_C059")
        vat_id = None
        for sg3 in children(group, "G_SG3"):
            rff = child(sg3, "S_RFF")
            c506 = child(rff, "C_C506")
            if text_child(c506, "D_1153") == "VA":
                vat_id = text_child(c506, "D_1154")
                break
        address_lines = [
            value
            for value in (
                text_child(c059, "D_3042"),
                text_child(c059, "D_3042_2"),
            )
            if value
        ]
        return Party(
            name=text_child(c080, "D_3036"),
            address_lines=address_lines,
            tax_id=text_child(c082, "D_3039"),
            vat_id=vat_id,
            country_code=text_child(nad, "D_3207"),
        )
    return Party()


def _dtm_value(root: etree._Element, code: str) -> str | None:
    invoic = child(root, "M_INVOIC")
    for dtm in children(invoic, "S_DTM"):
        c507 = child(dtm, "C_C507")
        if text_child(c507, "D_2005") == code:
            return text_child(c507, "D_2380")
    return None


def parse_eslog(root: etree._Element) -> InvoiceModel:
    invoic = child(root, "M_INVOIC")
    if invoic is None:
        raise ValueError("The e-SLOG M_INVOIC container is missing.")
    document_name = child(child(invoic, "S_BGM"), "C_C002")
    source_type_code = text_child(document_name, "D_1001")
    if source_type_code not in {"380", "381"}:
        raise ValueError("The e-SLOG document type is not Invoice or CreditNote.")
    document_type = "credit_note" if source_type_code == "381" else "invoice"
    invoice_number = text_child(
        child(child(invoic, "S_BGM"), "C_C106"),
        "D_1004",
    )
    issue_date = _dtm_value(root, "137")
    due_date = _dtm_value(root, "13")

    currency = None
    for sg7 in children(invoic, "G_SG7"):
        cux = child(sg7, "S_CUX")
        if cux is not None:
            c504 = child(cux, "C_C504")
            currency = text_child(c504, "D_6345")
            if currency:
                break

    lines: list[InvoiceLine] = []
    taxes: list[TaxBreakdown] = []
    for line_group in children(invoic, "G_SG26"):
        lin = child(line_group, "S_LIN")
        position = text_child(lin, "D_1082")
        description = None
        for imd in children(line_group, "S_IMD"):
            c273 = child(imd, "C_C273")
            description = text_child(c273, "D_7008")
            if description:
                break
        quantity = None
        qty = child(line_group, "S_QTY")
        c186 = child(qty, "C_C186")
        quantity = text_child(c186, "D_6060")
        net_amount = None
        for sg27 in children(line_group, "G_SG27"):
            moa = child(sg27, "S_MOA")
            c516 = child(moa, "C_C516")
            qualifier = text_child(c516, "D_5025")
            amount = decimal_or_none(text_child(c516, "D_5004"))
            if qualifier == "203":
                net_amount = amount
        unit_price = None
        for sg29 in children(line_group, "G_SG29"):
            pri = child(sg29, "S_PRI")
            c509 = child(pri, "C_C509")
            if text_child(c509, "D_5125") == "AAA":
                unit_price = decimal_or_none(text_child(c509, "D_5118"))
                break
        tax_rate = None
        tax_amount = None
        for sg34 in children(line_group, "G_SG34"):
            tax = child(sg34, "S_TAX")
            c243 = child(tax, "C_C243")
            tax_rate = decimal_or_none(text_child(c243, "D_5278"))
            for moa in children(sg34, "S_MOA"):
                c516 = child(moa, "C_C516")
                if text_child(c516, "D_5025") == "124":
                    tax_amount = decimal_or_none(text_child(c516, "D_5004"))
                    break
        lines.append(
            InvoiceLine(
                position=position,
                description=description or "",
                quantity=quantity,
                unit=text_child(c186, "D_6411"),
                unit_price=unit_price,
                net_amount=net_amount,
                tax_rate=tax_rate,
                tax_amount=tax_amount,
            )
        )

    net = gross = tax_total = payable = None
    for sg50 in children(invoic, "G_SG50"):
        moa = child(sg50, "S_MOA")
        c516 = child(moa, "C_C516")
        qualifier = text_child(c516, "D_5025")
        amount = decimal_or_none(text_child(c516, "D_5004"))
        if qualifier == "79":
            net = amount
        elif qualifier == "388":
            gross = amount
        elif qualifier == "125":
            tax_total = amount
        elif qualifier == "9":
            payable = amount

    unmapped: list[UnmappedField] = []
    append_unmapped(
        unmapped,
        invoic,
        (
            "S_PAI",
            "S_ALI",
            "S_FTX",
            "G_SG1",
            "G_SG6",
            "G_SG8",
            "G_SG9",
            "G_SG12",
            "G_SG14",
            "G_SG16",
            "G_SG24",
            "S_UNS",
            "S_CNT",
            "G_SG52",
            "G_SG53",
            "S_UNT",
        ),
    )
    for dtm in children(invoic, "S_DTM"):
        qualifier = text_child(child(dtm, "C_C507"), "D_2005")
        if qualifier not in {"13", "137"}:
            unmapped.append(
                UnmappedField(
                    label="S_DTM",
                    value=etree.tostring(dtm, encoding="unicode", with_tail=False),
                    source_path=dtm.getroottree().getpath(dtm),
                    context={
                        "parent": "M_INVOIC",
                        "namespace": etree.QName(dtm).namespace or "",
                    },
                )
            )

    return InvoiceModel(
        document_title="Credit note" if document_type == "credit_note" else "Invoice",
        invoice_number=invoice_number,
        invoice_type=document_type,
        document_type=untdid_document_type(source_type_code),
        source_document_type_code=source_type_code,
        issue_date=issue_date,
        due_date=due_date,
        currency=currency,
        seller=_party(invoic, "SE"),
        buyer=_party(invoic, "BY"),
        lines=lines,
        taxes=taxes,
        totals=MonetaryTotals(
            net_amount=net,
            tax_amount=tax_total,
            gross_amount=gross,
            amount_due=payable or gross,
        ),
        payment=Payment(),
        unmapped_fields=unmapped,
    )
