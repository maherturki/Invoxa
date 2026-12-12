from lxml import etree

from app.formats.base import (
    append_unmapped,
    child,
    children,
    decimal_or_none,
    ksef_document_type,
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
    SupportingDocument,
    TaxBreakdown,
    UnmappedField,
)


def _party(container: etree._Element | None) -> Party:
    if container is None:
        return Party()
    identity = child(container, "DaneIdentyfikacyjne")
    address = child(container, "Adres")
    contact = child(container, "DaneKontaktowe")
    address_lines = [
        value
        for value in (
            text_child(address, "AdresL1"),
            text_child(address, "AdresL2"),
        )
        if value
    ]
    return Party(
        name=text_child(identity, "Nazwa"),
        address_lines=address_lines,
        tax_id=text_child(identity, "NIP"),
        vat_id=text_child(identity, "NrVatUE"),
        email=text_child(contact, "Email"),
        phone=text_child(contact, "Telefon"),
        country_code=text_child(address, "KodKraju"),
    )


def parse_ksef(root: etree._Element) -> InvoiceModel:
    seller = _party(child(root, "Podmiot1"))
    buyer = _party(child(root, "Podmiot2"))
    fa = child(root, "Fa")

    lines: list[InvoiceLine] = []
    unmapped: list[UnmappedField] = []
    known_line_fields = {
        "NrWierszaFa",
        "UU_ID",
        "P_7",
        "P_8A",
        "P_8B",
        "P_9A",
        "P_11",
        "P_12",
    }
    for line_node in children(fa, "FaWiersz"):
        position = text_child(line_node, "NrWierszaFa")
        description = text_child(line_node, "P_7") or ""
        lines.append(
            InvoiceLine(
                position=position,
                description=description,
                quantity=text_child(line_node, "P_8B"),
                unit=text_child(line_node, "P_8A"),
                unit_price=decimal_or_none(text_child(line_node, "P_9A")),
                net_amount=decimal_or_none(text_child(line_node, "P_11")),
                tax_rate=decimal_or_none(text_child(line_node, "P_12")),
                product_identifiers=[
                    text_child(line_node, "UU_ID"),
                ]
                if text_child(line_node, "UU_ID")
                else [],
            )
        )
        for node in line_node:
            if isinstance(node.tag, str) and etree.QName(node).localname not in known_line_fields:
                unmapped.append(
                    UnmappedField(
                        label=etree.QName(node).localname,
                        value=xml_value(node),
                        source_path=node.getroottree().getpath(node),
                    )
                )

    taxes: list[TaxBreakdown] = []
    tax_fields = (
        ("P_13_1", "P_14_1", "23"),
        ("P_13_2", "P_14_2", "8"),
        ("P_13_3", "P_14_3", "5"),
        ("P_13_4", "P_14_4", "0"),
    )
    for taxable_name, tax_name, category in tax_fields:
        taxable = decimal_or_none(text_child(fa, taxable_name))
        tax = decimal_or_none(text_child(fa, tax_name))
        if taxable is not None or tax is not None:
            taxes.append(
                TaxBreakdown(
                    category=category,
                    taxable_amount=taxable,
                    tax_amount=tax,
                )
            )

    payments: list[Payment] = []
    terms = text_child(fa, "Platnosc")
    for payment in children(fa, "Platnosc"):
        account = text_child(payment, "RachunekBankowy")
        iban = text_child(payment, "NrRB")
        payments.append(
            Payment(
                iban=iban or account,
                reference=text_child(payment, "Tytulem"),
                terms=terms,
            )
        )

    references: list[str] = []
    for reference in children(fa, "NrDodatkowegoDokumentu"):
        value = reference.text.strip() if reference.text else None
        if value:
            references.append(value)
    preceding_invoice_references: list[DocumentReference] = []
    for correction in children(fa, "DaneFaKorygowanej"):
        identifier = text_child(correction, "NrFaKorygowanej")
        if identifier:
            reference = DocumentReference(
                identifier=identifier,
                reference_type="correction",
                issue_date=text_child(correction, "DataWystFaKorygowanej"),
                source_path=correction.getroottree().getpath(correction),
                source_data=xml_value(correction),
                source_identifiers={
                    etree.QName(node).localname: node.text
                    for node in correction
                    if isinstance(node.tag, str) and node.text and node.text.strip()
                },
            )
            preceding_invoice_references.append(reference)

    supporting_documents: list[SupportingDocument] = []
    for node in children(fa, "DodatkowyOpis"):
        supporting_documents.append(
            SupportingDocument(
                identifier=text_child(node, "Klucz"),
                description=text_child(node, "Wartosc"),
            )
        )

    for extra in children(root, "Zalacznik"):
        unmapped.append(
            UnmappedField(
                label="Zalacznik",
                value=xml_value(extra),
                source_path=extra.getroottree().getpath(extra),
            )
        )

    append_unmapped(
        unmapped,
        fa,
        (
            "Adnotacje",
            "WarunkiTransakcji",
            "Podmiot1K",
            "Podmiot2K",
            "PodmiotUpowazniony",
        ),
    )

    source_type_code = text_child(fa, "RodzajFaktury")
    return InvoiceModel(
        document_title="Invoice",
        invoice_number=text_child(fa, "P_2"),
        invoice_type=source_type_code,
        document_type=ksef_document_type(source_type_code),
        source_document_type_code=source_type_code,
        correction_reason=text_child(fa, "PrzyczynaKorekty"),
        correction_type_code=text_child(fa, "TypKorekty"),
        correction_period=text_child(fa, "OkresFaKorygowanej"),
        corrected_invoice_number=text_child(fa, "NrFaKorygowany"),
        issue_date=text_child(fa, "P_1"),
        due_date=text_child(fa, "TerminPlatnosci"),
        currency=text_child(fa, "KodWaluty"),
        seller=seller,
        buyer=buyer,
        lines=lines,
        adjustments=[],
        taxes=taxes,
        totals=MonetaryTotals(
            net_amount=decimal_or_none(text_child(fa, "P_13")),
            tax_amount=decimal_or_none(text_child(fa, "P_14")),
            gross_amount=decimal_or_none(text_child(fa, "P_15")),
            amount_due=decimal_or_none(text_child(fa, "P_15")),
        ),
        payment=payments[0] if payments else Payment(),
        payments=payments,
        notes=[],
        references=references,
        preceding_invoice_references=preceding_invoice_references,
        supporting_documents=supporting_documents,
        unmapped_fields=unmapped,
    )
