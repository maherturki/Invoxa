from lxml import etree

from app.formats.base import (
    append_unmapped,
    child,
    children,
    decimal_or_none,
    fatturapa_document_type,
    node_text,
    text_child,
    xml_value,
)
from app.normalization.invoice_model import (
    DeliveryDetails,
    DocumentReference,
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
    if container is None:
        return Party()
    details = child(container, "DatiAnagrafici")
    person = child(details, "Anagrafica")
    seat = child(container, "Sede")
    vat = child(details, "IdFiscaleIVA")
    contacts = child(container, "Contatti")
    return Party(
        name=text_child(person, "Denominazione") or text_child(person, "Nome"),
        address_lines=[
            value
            for value in (
                text_child(seat, "Indirizzo"),
                text_child(seat, "NumeroCivico"),
                text_child(seat, "CAP"),
                text_child(seat, "Comune"),
                text_child(seat, "Provincia"),
            )
            if value
        ],
        tax_id=text_child(details, "CodiceFiscale"),
        vat_id=text_child(vat, "IdCodice"),
        email=text_child(contacts, "Email"),
        phone=text_child(contacts, "Telefono"),
        country_code=text_child(seat, "Nazione"),
    )


def _line(node: etree._Element) -> tuple[InvoiceLine, list[InvoiceAdjustment]]:
    identifiers = []
    for code in children(node, "CodiceArticolo"):
        value = text_child(code, "CodiceValore")
        kind = text_child(code, "CodiceTipo")
        if value:
            identifiers.append(f"{kind}:{value}" if kind else value)
    line = InvoiceLine(
        position=text_child(node, "NumeroLinea"),
        description=text_child(node, "Descrizione") or "",
        quantity=text_child(node, "Quantita"),
        unit=text_child(node, "UnitaMisura"),
        unit_price=decimal_or_none(text_child(node, "PrezzoUnitario")),
        net_amount=decimal_or_none(text_child(node, "PrezzoTotale")),
        tax_rate=decimal_or_none(text_child(node, "AliquotaIVA")),
        product_identifiers=identifiers,
    )
    adjustments = [
        InvoiceAdjustment(
            kind="charge" if text_child(adjustment, "Tipo") == "MG" else "discount",
            reason=text_child(adjustment, "Descrizione"),
            amount=decimal_or_none(text_child(adjustment, "Importo")),
            tax_rate=decimal_or_none(text_child(node, "AliquotaIVA")),
        )
        for adjustment in children(node, "ScontoMaggiorazione")
    ]
    return line, adjustments


def parse_fatturapa(root: etree._Element) -> InvoiceModel:
    header = child(root, "FatturaElettronicaHeader")
    bodies = children(root, "FatturaElettronicaBody")
    first_body = bodies[0] if bodies else None
    general = child(child(first_body, "DatiGenerali"), "DatiGeneraliDocumento")

    raw_lines: list[InvoiceLine] = []
    adjustments: list[InvoiceAdjustment] = []
    for body in bodies:
        goods_services = child(body, "DatiBeniServizi")
        for node in children(goods_services, "DettaglioLinee"):
            line, line_adjustments = _line(node)
            raw_lines.append(line)
            adjustments.extend(line_adjustments)

    taxes: list[TaxBreakdown] = []
    for body in bodies:
        goods_services = child(body, "DatiBeniServizi")
        for summary in children(goods_services, "DatiRiepilogo"):
            taxes.append(
                TaxBreakdown(
                    category=text_child(summary, "Natura"),
                    tax_rate=decimal_or_none(text_child(summary, "AliquotaIVA")),
                    taxable_amount=decimal_or_none(
                        text_child(summary, "ImponibileImporto")
                    ),
                    tax_amount=decimal_or_none(text_child(summary, "Imposta")),
                )
            )

    payments: list[Payment] = []
    for body in bodies:
        for payment_group in children(body, "DatiPagamento"):
            conditions = text_child(payment_group, "CondizioniPagamento")
            for details in children(payment_group, "DettaglioPagamento"):
                payments.append(
                    Payment(
                        iban=text_child(details, "IBAN"),
                        bic=text_child(details, "BIC"),
                        reference=text_child(details, "RiferimentoPagamento"),
                        terms=conditions or text_child(details, "ModalitaPagamento"),
                    )
                )

    references: list[str] = []
    document_references: list[DocumentReference] = []
    preceding_invoice_references: list[DocumentReference] = []
    for body in bodies:
        general_data = child(body, "DatiGenerali")
        for reference_group in (
            "DatiOrdineAcquisto",
            "DatiContratto",
            "DatiConvenzione",
            "DatiRicezione",
            "DatiFattureCollegate",
            "DatiDDT",
        ):
            for reference in children(general_data, reference_group):
                identifier = text_child(reference, "IdDocumento")
                if identifier:
                    references.append(identifier)
                    reference_type = (
                        "preceding_invoice"
                        if reference_group == "DatiFattureCollegate"
                        else "other"
                    )
                    document_reference = DocumentReference(
                        identifier=identifier,
                        reference_type=reference_type,
                        issue_date=text_child(reference, "Data"),
                        source_path=reference.getroottree().getpath(reference),
                        source_data=xml_value(reference),
                    )
                    document_references.append(document_reference)
                    if reference_type == "preceding_invoice":
                        preceding_invoice_references.append(document_reference)

    supporting_documents = []
    for body in bodies:
        for attachment_group in children(body, "Allegati"):
            for attachment in children(attachment_group, "Allegato"):
                supporting_documents.append(
                    SupportingDocument(
                        identifier=text_child(attachment, "NomeAttachment"),
                        description=text_child(attachment, "DescrizioneAttachment"),
                    )
                )

    unmapped_fields: list[UnmappedField] = []
    for body in bodies:
        goods_services = child(body, "DatiBeniServizi")
        for line in children(goods_services, "DettaglioLinee"):
            for extra in children(line, "AltriDatiGestionali"):
                unmapped_fields.append(
                    UnmappedField(
                        label="AltriDatiGestionali",
                        value=xml_value(extra),
                        source_path=extra.getroottree().getpath(extra),
                    )
                )
            append_unmapped(unmapped_fields, line, ("ScontoMaggiorazione",))
    append_unmapped(
        unmapped_fields,
        first_body,
        ("DatiBollo", "DatiRitenuta", "DatiCassaPrevidenziale"),
    )

    seller = _party(child(header, "CedentePrestatore"))
    buyer = _party(child(header, "CessionarioCommittente"))
    totals = text_child(general, "ImportoTotaleDocumento")
    payment_details = [
        detail
        for body in bodies
        for payment_group in children(body, "DatiPagamento")
        for detail in children(payment_group, "DettaglioPagamento")
    ]
    notes = [
        value
        for body in bodies
        for group in children(child(body, "DatiGenerali"), "DatiGeneraliDocumento")
        for note in children(group, "Causale")
        if (value := node_text(note)) is not None
    ]
    source_type_code = text_child(general, "TipoDocumento")
    transport = child(first_body, "DatiTrasporto")
    delivery_address = child(transport, "IndirizzoResa")
    delivery = (
        DeliveryDetails(
            name=text_child(delivery_address, "Descrizione"),
            address_lines=[
                value
                for value in (
                    text_child(delivery_address, "Indirizzo"),
                    text_child(delivery_address, "NumeroCivico"),
                    text_child(delivery_address, "CAP"),
                    text_child(delivery_address, "Comune"),
                    text_child(delivery_address, "Provincia"),
                )
                if value
            ],
            country_code=text_child(delivery_address, "Nazione"),
            delivery_date=text_child(transport, "DataOraConsegna"),
            source_path=transport.getroottree().getpath(transport),
            source_data=xml_value(transport),
        )
        if transport is not None
        else None
    )

    return InvoiceModel(
        document_title="Invoice",
        invoice_number=text_child(general, "Numero"),
        invoice_type=source_type_code,
        document_type=fatturapa_document_type(source_type_code),
        source_document_type_code=source_type_code,
        issue_date=text_child(general, "Data"),
        due_date=text_child(payment_details[0], "DataScadenzaPagamento")
        if payment_details
        else None,
        currency=text_child(general, "Divisa"),
        purchase_order=text_child(
            child(
                child(first_body, "DatiGenerali"),
                "DatiOrdineAcquisto",
            ),
            "IdDocumento",
        ),
        contract_reference=text_child(
            child(child(first_body, "DatiGenerali"), "DatiContratto"),
            "IdDocumento",
        ),
        seller=seller,
        buyer=buyer,
        lines=raw_lines,
        adjustments=adjustments,
        taxes=taxes,
        totals=MonetaryTotals(
            net_amount=None,
            tax_amount=None,
            gross_amount=decimal_or_none(totals),
        ),
        payment=payments[0] if payments else Payment(),
        payments=payments,
        delivery=delivery,
        notes=notes,
        references=references,
        document_references=document_references,
        preceding_invoice_references=preceding_invoice_references,
        supporting_documents=supporting_documents,
        unmapped_fields=unmapped_fields,
    )
