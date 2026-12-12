from decimal import Decimal

from lxml import etree

from app.formats.base import (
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
    Withholding,
)

_MAPPED_CHILDREN = {
    "FatturaElettronica": {"FatturaElettronicaHeader", "FatturaElettronicaBody"},
    "FatturaElettronicaHeader": {"CedentePrestatore", "CessionarioCommittente"},
    "CedentePrestatore": {"DatiAnagrafici", "Sede", "Contatti"},
    "CessionarioCommittente": {"DatiAnagrafici", "Sede", "Contatti"},
    "DatiAnagrafici": {"IdFiscaleIVA", "CodiceFiscale", "Anagrafica"},
    "IdFiscaleIVA": {"IdPaese", "IdCodice"},
    "Anagrafica": {"Denominazione", "Nome", "Cognome"},
    "Sede": {"Indirizzo", "NumeroCivico", "CAP", "Comune", "Provincia", "Nazione"},
    "Contatti": {"Email", "Telefono"},
    "FatturaElettronicaBody": {
        "DatiGenerali",
        "DatiBeniServizi",
        "DatiPagamento",
        "Allegati",
    },
    "DatiGenerali": {
        "DatiGeneraliDocumento",
        "DatiOrdineAcquisto",
        "DatiContratto",
        "DatiConvenzione",
        "DatiRicezione",
        "DatiFattureCollegate",
        "DatiDDT",
        "DatiTrasporto",
    },
    "DatiGeneraliDocumento": {
        "TipoDocumento",
        "Divisa",
        "Data",
        "Numero",
        "DatiRitenuta",
        "ScontoMaggiorazione",
        "ImportoTotaleDocumento",
        "Causale",
    },
    "DatiRitenuta": {
        "TipoRitenuta",
        "ImportoRitenuta",
        "AliquotaRitenuta",
        "CausalePagamento",
    },
    "ScontoMaggiorazione": {"Tipo", "Percentuale", "Importo"},
    "DatiBeniServizi": {"DettaglioLinee", "DatiRiepilogo"},
    "DettaglioLinee": {
        "NumeroLinea",
        "Descrizione",
        "Quantita",
        "UnitaMisura",
        "PrezzoUnitario",
        "PrezzoTotale",
        "AliquotaIVA",
        "CodiceArticolo",
        "ScontoMaggiorazione",
    },
    "CodiceArticolo": {"CodiceTipo", "CodiceValore"},
    "DatiRiepilogo": {"Natura", "AliquotaIVA", "ImponibileImporto", "Imposta"},
    "DatiDocumentiCorrelati": {
        "IdDocumento",
        "Data",
        "NumeroDDT",
        "DataDDT",
    },
    "DatiOrdineAcquisto": {"IdDocumento", "Data"},
    "DatiContratto": {"IdDocumento", "Data"},
    "DatiConvenzione": {"IdDocumento", "Data"},
    "DatiRicezione": {"IdDocumento", "Data"},
    "DatiFattureCollegate": {"IdDocumento", "Data"},
    "DatiDDT": {"IdDocumento", "Data", "NumeroDDT", "DataDDT"},
    "DatiTrasporto": {"IndirizzoResa", "DataOraConsegna"},
    "IndirizzoResa": {
        "Descrizione",
        "Indirizzo",
        "NumeroCivico",
        "CAP",
        "Comune",
        "Provincia",
        "Nazione",
    },
    "DatiPagamento": {"CondizioniPagamento", "DettaglioPagamento"},
    "DettaglioPagamento": {
        "ModalitaPagamento",
        "DataScadenzaPagamento",
        "IBAN",
        "BIC",
        "RiferimentoPagamento",
        "ImportoPagamento",
    },
    "Allegati": {"Allegato"},
    "Allegato": {"NomeAttachment", "DescrizioneAttachment"},
}

_REFERENCE_GROUPS = {
    "DatiOrdineAcquisto": "order",
    "DatiContratto": "contract",
    "DatiConvenzione": "other",
    "DatiRicezione": "other",
    "DatiFattureCollegate": "preceding_invoice",
    "DatiDDT": "delivery",
}


def _party(container: etree._Element | None) -> Party:
    if container is None:
        return Party()
    details = child(container, "DatiAnagrafici")
    person = child(details, "Anagrafica")
    seat = child(container, "Sede")
    vat = child(details, "IdFiscaleIVA")
    contacts = child(container, "Contatti")
    vat_code = text_child(vat, "IdCodice")
    vat_country = text_child(vat, "IdPaese")
    first_name = text_child(person, "Nome")
    surname = text_child(person, "Cognome")
    return Party(
        name=text_child(person, "Denominazione")
        or " ".join(value for value in (first_name, surname) if value) or None,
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
        vat_id=f"{vat_country}{vat_code}" if vat_country and vat_code else vat_code,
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
            amount=decimal_or_none(text_child(adjustment, "Importo")),
            percentage=decimal_or_none(text_child(adjustment, "Percentuale")),
            tax_rate=line.tax_rate,
        )
        for adjustment in children(node, "ScontoMaggiorazione")
    ]
    return line, adjustments


def _append_unmapped_tree(
    target: list[UnmappedField],
    node: etree._Element,
    first_body: etree._Element | None,
) -> None:
    parent_name = etree.QName(node).localname
    for descendant in (item for item in node if isinstance(item.tag, str)):
        name = etree.QName(descendant).localname
        if parent_name == "FatturaElettronica" and name == "FatturaElettronicaBody":
            if descendant is not first_body:
                target.append(
                    UnmappedField(
                        label=name,
                        value=xml_value(descendant),
                        source_path=descendant.getroottree().getpath(descendant),
                    )
                )
                continue
        if name in _MAPPED_CHILDREN.get(parent_name, set()):
            _append_unmapped_tree(target, descendant, first_body)
            continue
        target.append(
            UnmappedField(
                label=name,
                value=xml_value(descendant),
                source_path=descendant.getroottree().getpath(descendant),
                context={
                    "parent": parent_name,
                    "namespace": etree.QName(node).namespace or "",
                },
            )
        )


def parse_fatturapa(root: etree._Element) -> InvoiceModel:
    header = child(root, "FatturaElettronicaHeader")
    bodies = children(root, "FatturaElettronicaBody")
    first_body = bodies[0] if bodies else None
    general_data = child(first_body, "DatiGenerali")
    general = child(general_data, "DatiGeneraliDocumento")
    goods_services = child(first_body, "DatiBeniServizi")

    raw_lines: list[InvoiceLine] = []
    adjustments: list[InvoiceAdjustment] = []
    for node in children(goods_services, "DettaglioLinee"):
        line, line_adjustments = _line(node)
        raw_lines.append(line)
        adjustments.extend(line_adjustments)

    for adjustment in children(general, "ScontoMaggiorazione"):
        adjustments.append(
            InvoiceAdjustment(
                kind="charge" if text_child(adjustment, "Tipo") == "MG" else "discount",
                amount=decimal_or_none(text_child(adjustment, "Importo")),
                percentage=decimal_or_none(text_child(adjustment, "Percentuale")),
            )
        )

    summaries = children(goods_services, "DatiRiepilogo")
    taxes = [
        TaxBreakdown(
            category=text_child(summary, "Natura"),
            tax_rate=decimal_or_none(text_child(summary, "AliquotaIVA")),
            taxable_amount=decimal_or_none(text_child(summary, "ImponibileImporto")),
            tax_amount=decimal_or_none(text_child(summary, "Imposta")),
        )
        for summary in summaries
    ]

    payments: list[Payment] = []
    for payment_group in children(first_body, "DatiPagamento"):
        conditions = text_child(payment_group, "CondizioniPagamento")
        for details in children(payment_group, "DettaglioPagamento"):
            payments.append(
                Payment(
                    iban=text_child(details, "IBAN"),
                    bic=text_child(details, "BIC"),
                    reference=text_child(details, "RiferimentoPagamento"),
                    terms=conditions,
                    method_code=text_child(details, "ModalitaPagamento"),
                    condition_code=conditions,
                    amount=decimal_or_none(text_child(details, "ImportoPagamento")),
                    due_date=text_child(details, "DataScadenzaPagamento"),
                )
            )

    withholdings = [
        Withholding(
            type_code=text_child(node, "TipoRitenuta"),
            amount=decimal_or_none(text_child(node, "ImportoRitenuta")),
            rate=decimal_or_none(text_child(node, "AliquotaRitenuta")),
            payment_reason_code=text_child(node, "CausalePagamento"),
        )
        for node in children(general, "DatiRitenuta")
    ]

    references: list[str] = []
    document_references: list[DocumentReference] = []
    preceding_invoice_references: list[DocumentReference] = []
    for group_name, reference_type in _REFERENCE_GROUPS.items():
        for reference in children(general_data, group_name):
            identifier = text_child(reference, "IdDocumento") or text_child(
                reference, "NumeroDDT"
            )
            if not identifier:
                continue
            references.append(identifier)
            document_reference = DocumentReference(
                identifier=identifier,
                reference_type=reference_type,
                issue_date=text_child(reference, "Data")
                or text_child(reference, "DataDDT"),
                source_path=reference.getroottree().getpath(reference),
                source_data=xml_value(reference),
            )
            document_references.append(document_reference)
            if reference_type == "preceding_invoice":
                preceding_invoice_references.append(document_reference)

    supporting_documents = [
        SupportingDocument(
            identifier=text_child(attachment, "NomeAttachment"),
            description=text_child(attachment, "DescrizioneAttachment"),
        )
        for group in children(first_body, "Allegati")
        for attachment in children(group, "Allegato")
    ]

    notes = [
        value
        for note in children(general, "Causale")
        if (value := node_text(note)) is not None
    ]
    source_type_code = text_child(general, "TipoDocumento")
    document_type = fatturapa_document_type(source_type_code)
    document_title = {
        "credit_note": "Credit note",
        "debit_note": "Debit note",
        "advance": "Advance invoice",
        "self_billed": "Self-billed invoice",
        "other": "Other document",
    }.get(document_type, "Invoice" if document_type == "invoice" else "Unknown document")
    delivery_data = child(general_data, "DatiTrasporto")
    delivery_address = child(delivery_data, "IndirizzoResa")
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
            delivery_date=text_child(delivery_data, "DataOraConsegna"),
            source_path=delivery_data.getroottree().getpath(delivery_data),
            source_data=xml_value(delivery_data),
        )
        if delivery_data is not None
        else None
    )

    unmapped_fields: list[UnmappedField] = []
    _append_unmapped_tree(unmapped_fields, root, first_body)
    net_values = [tax.taxable_amount for tax in taxes]
    tax_values = [tax.tax_amount for tax in taxes]

    return InvoiceModel(
        document_title=document_title,
        invoice_number=text_child(general, "Numero"),
        invoice_type=source_type_code,
        document_type=document_type,
        source_document_type_code=source_type_code,
        issue_date=text_child(general, "Data"),
        due_date=payments[0].due_date if payments else None,
        currency=text_child(general, "Divisa"),
        purchase_order=text_child(
            child(general_data, "DatiOrdineAcquisto"),
            "IdDocumento",
        ),
        contract_reference=text_child(
            child(general_data, "DatiContratto"),
            "IdDocumento",
        ),
        seller=_party(child(header, "CedentePrestatore")),
        buyer=_party(child(header, "CessionarioCommittente")),
        lines=raw_lines,
        adjustments=adjustments,
        withholdings=withholdings,
        taxes=taxes,
        totals=MonetaryTotals(
            net_amount=(
                sum(net_values, Decimal(0))
                if net_values and all(value is not None for value in net_values)
                else None
            ),
            tax_amount=(
                sum(tax_values, Decimal(0))
                if tax_values and all(value is not None for value in tax_values)
                else None
            ),
            gross_amount=decimal_or_none(text_child(general, "ImportoTotaleDocumento")),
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
