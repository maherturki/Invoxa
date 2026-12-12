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
    DeliveryDetails,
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
    identity_values = {
        etree.QName(node).localname: node.text.strip()
        for node in identity
        if isinstance(node.tag, str) and node.text and node.text.strip()
    } if identity is not None else {}
    return Party(
        name=text_child(identity, "Nazwa"),
        address_lines=address_lines,
        tax_id=text_child(identity, "NIP"),
        vat_id=text_child(identity, "NrVatUE"),
        email=text_child(contact, "Email"),
        phone=text_child(contact, "Telefon"),
        country_code=text_child(address, "KodKraju"),
        eori=text_child(identity, "NrEORI"),
        gln=text_child(identity, "GLN"),
        customer_id=text_child(container, "NrKlienta"),
        role_code=text_child(container, "Rola"),
        source_identifiers=identity_values,
    )


def _third_party(container: etree._Element | None) -> Party:
    party = _party(container)
    if container is not None:
        party.source_identifiers.update(
            {
                etree.QName(node).localname: node.text.strip()
                for node in container
                if isinstance(node.tag, str)
                and node.text
                and node.text.strip()
                and etree.QName(node).localname not in {"DaneIdentyfikacyjne", "Adres", "DaneKontaktowe"}
            }
        )
    party.role_code = text_child(container, "Rola")
    return party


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
        "P_9B",
        "P_10",
        "P_11A",
        "P_11Vat",
        "GTU",
        "Procedura",
        "P_12Z",
        "Indeks",
        "GTIN",
        "PKWiU",
        "CN",
        "PKOB",
    }
    for line_node in children(fa, "FaWiersz"):
        position = text_child(line_node, "NrWierszaFa")
        description = text_child(line_node, "P_7") or ""
        uu_ids = [
            value
            for value in (
                text_child(line_node, "UU_ID"),
                text_child(line_node, "Indeks"),
                text_child(line_node, "GTIN"),
                text_child(line_node, "PKWiU"),
                text_child(line_node, "CN"),
                text_child(line_node, "PKOB"),
            )
            if value
        ]
        lines.append(
            InvoiceLine(
                position=position,
                description=description,
                quantity=text_child(line_node, "P_8B"),
                unit=text_child(line_node, "P_8A"),
                unit_price=decimal_or_none(text_child(line_node, "P_9A")),
                net_amount=decimal_or_none(text_child(line_node, "P_11")),
                tax_rate=decimal_or_none(text_child(line_node, "P_12")),
                tax_amount=decimal_or_none(text_child(line_node, "P_11Vat")),
                gross_amount=decimal_or_none(text_child(line_node, "P_11A")),
                discount_amount=decimal_or_none(text_child(line_node, "P_10")),
                product_identifiers=uu_ids,
                gt_u_codes=[text for text in (text_child(line_node, "GTU"),) if text],
                procedure_codes=[
                    value
                    for value in (
                        text_child(line_node, "Procedura"),
                        text_child(line_node, "P_12Z"),
                    )
                    if value
                ],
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
        ("P_13_5", "P_14_5", "special"),
        ("P_13_6_1", None, "exempt"),
        ("P_13_6_2", None, "non_taxable_domestic"),
        ("P_13_6_3", None, "non_taxable_import"),
        ("P_13_7", None, "reverse_charge"),
        ("P_13_8", None, "margin_procedure"),
        ("P_13_9", None, "other"),
        ("P_13_10", None, "reverse_charge_domestic"),
        ("P_13_11", None, "margin"),
    )
    for taxable_name, tax_name, category in tax_fields:
        taxable = decimal_or_none(text_child(fa, taxable_name))
        tax = decimal_or_none(text_child(fa, tax_name)) if tax_name else None
        if taxable is not None or tax is not None:
            taxes.append(
                TaxBreakdown(
                    category=category,
                    taxable_amount=taxable,
                    tax_amount=tax,
                    tax_rate=decimal_or_none(category) if category not in {
                        "special", "exempt", "non_taxable_domestic",
                        "non_taxable_import", "reverse_charge",
                        "margin_procedure", "other", "reverse_charge_domestic",
                        "margin",
                    } else None,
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
                method_code=text_child(payment, "FormaPlatnosci"),
                paid=text_child(payment, "Zaplacono"),
                paid_date=text_child(payment, "DataZaplaty"),
                bank_name=text_child(payment, "NazwaBanku"),
                bic=text_child(payment, "SWIFT"),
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
        ksef_id = text_child(correction, "NrKSeFFaKorygowanej")
        identifier = identifier or ksef_id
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

    for advance in children(fa, "FakturaZaliczkowa"):
        identifier = text_child(advance, "NrFaZaliczkowej") or text_child(
            advance, "NrKSeFFaZaliczkowej"
        )
        if identifier:
            preceding_invoice_references.append(
                DocumentReference(
                    identifier=identifier,
                    reference_type="preceding_invoice",
                    source_path=advance.getroottree().getpath(advance),
                    source_data=xml_value(advance),
                    source_identifiers={
                        etree.QName(node).localname: node.text.strip()
                        for node in advance
                        if isinstance(node.tag, str)
                        and node.text
                        and node.text.strip()
                    },
                )
            )

    supporting_documents: list[SupportingDocument] = []
    for node in children(fa, "DodatkowyOpis"):
        supporting_documents.append(
            SupportingDocument(
                identifier=text_child(node, "Klucz"),
                description=text_child(node, "Wartosc"),
            )
        )

    third_parties = [
        _third_party(node)
        for node in children(root, "Podmiot3")
    ]
    third_parties.extend(
        _third_party(node)
        for node in children(root, "PodmiotUpowazniony")
    )

    delivery_node = child(fa, "WysylkaDo")
    delivery = None
    if delivery_node is not None:
        delivery = DeliveryDetails(
            name=text_child(delivery_node, "Nazwa"),
            address_lines=[
                value
                for value in (
                    text_child(delivery_node, "AdresL1"),
                    text_child(delivery_node, "AdresL2"),
                )
                if value
            ],
            country_code=text_child(delivery_node, "KodKraju"),
            delivery_date=text_child(child(fa, "WarunkiTransakcji"), "DataWystawienia"),
            source_path=delivery_node.getroottree().getpath(delivery_node),
            source_data=xml_value(delivery_node),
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
    document_title = {
        "VAT": "Invoice",
        "ZAL": "Advance invoice",
        "ROZ": "Settlement invoice",
        "UPR": "Simplified invoice",
        "KOR": "Correction invoice",
        "KOR_ZAL": "Advance invoice correction",
        "KOR_ROZ": "Settlement invoice correction",
    }.get(source_type_code or "", "Invoice")
    conditions = child(fa, "WarunkiTransakcji")
    order_node = child(conditions, "Zamowienia")
    purchase_order = (
        text_child(order_node, "NrZamowienia")
        if order_node is not None
        else None
    )
    contract_node = child(conditions, "Umowy")
    contract_reference = (
        text_child(contract_node, "NrUmowy")
        if contract_node is not None
        else None
    )
    return InvoiceModel(
        document_title=document_title,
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
        purchase_order=purchase_order,
        contract_reference=contract_reference,
        seller=seller,
        buyer=buyer,
        third_parties=third_parties,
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
        delivery=delivery,
        notes=[],
        references=references,
        preceding_invoice_references=preceding_invoice_references,
        supporting_documents=supporting_documents,
        unmapped_fields=unmapped,
    )
