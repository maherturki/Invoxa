from html import escape

from app.normalization.invoice_model import InvoiceModel

LABELS = {
    "en": {
        "invoice": "Invoice",
        "seller": "Seller",
        "buyer": "Buyer",
        "details": "Invoice details",
        "number": "Invoice number",
        "issue": "Issue date",
        "due": "Due date",
        "lines": "Invoice lines",
        "description": "Description",
        "quantity": "Quantity",
        "unit": "Unit",
        "unitPrice": "Unit price",
        "net": "Net amount",
        "tax": "Tax",
        "taxes": "Tax breakdown",
        "totals": "Totals",
        "gross": "Gross amount",
        "dueAmount": "Amount due",
        "payment": "Payment information",
        "notes": "Notes and references",
        "currency": "Currency",
        "sourceWarning": "This PDF contains only source fields successfully identified. Unmapped source fields are listed below.",
    },
    "fr": {
        "invoice": "Facture",
        "seller": "Vendeur",
        "buyer": "Acheteur",
        "details": "Informations",
        "number": "Numéro",
        "issue": "Date d’émission",
        "due": "Échéance",
        "lines": "Lignes",
        "description": "Description",
        "quantity": "Quantité",
        "unit": "Unité",
        "unitPrice": "Prix unitaire",
        "net": "Montant net",
        "tax": "Taxe",
        "taxes": "Ventilation fiscale",
        "totals": "Totaux",
        "gross": "Montant brut",
        "dueAmount": "Montant dû",
        "payment": "Paiement",
        "notes": "Notes et références",
        "currency": "Devise",
        "sourceWarning": "Cette PDF contient uniquement les champs source identifiés. Les champs non associés sont indiqués ci-dessous.",
    },
    "de": {
        "invoice": "Rechnung",
        "seller": "Verkäufer",
        "buyer": "Käufer",
        "details": "Rechnungsdetails",
        "number": "Rechnungsnummer",
        "issue": "Ausstellungsdatum",
        "due": "Fälligkeitsdatum",
        "lines": "Rechnungspositionen",
        "description": "Beschreibung",
        "quantity": "Menge",
        "unit": "Einheit",
        "unitPrice": "Einzelpreis",
        "net": "Nettobetrag",
        "tax": "Steuer",
        "taxes": "Steueraufschlüsselung",
        "totals": "Summen",
        "gross": "Bruttobetrag",
        "dueAmount": "Fälliger Betrag",
        "payment": "Zahlungsinformationen",
        "notes": "Hinweise und Referenzen",
        "currency": "Währung",
        "sourceWarning": "Diese PDF enthält nur erfolgreich erkannte Quellfelder. Nicht zugeordnete Felder stehen unten.",
    },
    "it": {
        "invoice": "Fattura",
        "seller": "Venditore",
        "buyer": "Acquirente",
        "details": "Dettagli fattura",
        "number": "Numero fattura",
        "issue": "Data emissione",
        "due": "Scadenza",
        "lines": "Righe fattura",
        "description": "Descrizione",
        "quantity": "Quantità",
        "unit": "Unità",
        "unitPrice": "Prezzo unitario",
        "net": "Importo netto",
        "tax": "Imposta",
        "taxes": "Ripartizione imposte",
        "totals": "Totali",
        "gross": "Importo lordo",
        "dueAmount": "Importo dovuto",
        "payment": "Informazioni di pagamento",
        "notes": "Note e riferimenti",
        "currency": "Valuta",
        "sourceWarning": "Questo PDF contiene solo i campi sorgente identificati. I campi non associati sono elencati di seguito.",
    },
    "nl": {
        "invoice": "Factuur",
        "seller": "Verkoper",
        "buyer": "Koper",
        "details": "Factuurgegevens",
        "number": "Factuurnummer",
        "issue": "Uitgiftedatum",
        "due": "Vervaldatum",
        "lines": "Factuurregels",
        "description": "Omschrijving",
        "quantity": "Aantal",
        "unit": "Eenheid",
        "unitPrice": "Eenheidsprijs",
        "net": "Netto bedrag",
        "tax": "Belasting",
        "taxes": "Belastingoverzicht",
        "totals": "Totalen",
        "gross": "Brutobedrag",
        "dueAmount": "Verschuldigd bedrag",
        "payment": "Betalingsgegevens",
        "notes": "Notities en referenties",
        "currency": "Valuta",
        "sourceWarning": "Deze PDF bevat alleen bronvelden die succesvol zijn geïdentificeerd. Niet-toegewezen velden staan hieronder.",
    },
}


def fmt(value) -> str:
    return escape(str(value)) if value is not None else ""


def generate_pdf(invoice: InvoiceModel, language: str = "en") -> bytes:
    try:
        from weasyprint import HTML
    except (ImportError, OSError) as exc:
        raise RuntimeError(
            "PDF rendering runtime is unavailable on this server."
        ) from exc
    labels = LABELS.get(language, LABELS["en"])
    lines = "".join(
        "<tr>"
        f"<td>{fmt(line.position)}</td>"
        f"<td>{fmt(line.description)}</td>"
        f"<td>{fmt(line.quantity)} {fmt(line.unit)}</td>"
        f"<td>{fmt(line.unit_price)}</td>"
        f"<td>{fmt(line.net_amount)}</td>"
        f"<td>{fmt(line.tax_rate)}%</td>"
        "</tr>"
        for line in invoice.lines
    )
    taxes = "".join(
        "<tr>"
        f"<td>{fmt(tax.category)}</td>"
        f"<td>{fmt(tax.tax_rate)}%</td>"
        f"<td>{fmt(tax.taxable_amount)}</td>"
        f"<td>{fmt(tax.tax_amount)}</td>"
        "</tr>"
        for tax in invoice.taxes
    )
    unmapped = "".join(
        f"<tr><td>{fmt(field.label)}</td><td>{fmt(field.value)}</td><td>{fmt(field.source_path)}</td></tr>"
        for field in invoice.unmapped_fields
    )
    notes = "".join(f"<li>{fmt(note)}</li>" for note in invoice.notes)

    html = f"""
<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 18mm; @bottom-center {{ content: counter(page) " / " counter(pages); font-size: 9px; color: #52615B; }} }}
body {{ font-family: "Noto Sans", "DejaVu Sans", sans-serif; color: #26332F; font-size: 11px; }}
h1 {{ color: #183D35; margin: 0 0 18px; }} h2 {{ color: #183D35; font-size: 14px; border-bottom: 1px solid #E8ECE9; padding-bottom: 5px; }}
.header {{ display: flex; justify-content: space-between; }} .parties {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 14px 0; }}
.box {{ border: 1px solid #D8DFDB; border-radius: 6px; padding: 12px; }} table {{ width: 100%; border-collapse: collapse; margin: 8px 0 16px; }}
th {{ background: #183D35; color: white; text-align: left; padding: 7px 5px; }} td {{ border-bottom: 1px solid #E8ECE9; padding: 7px 5px; vertical-align: top; }}
.totals {{ width: 45%; margin-left: auto; }} .warning {{ background: #FFF8E7; border: 1px solid #E6CC8A; padding: 10px; margin: 12px 0; }}
</style></head><body>
<div class="header"><h1>{fmt(labels["invoice"])}</h1><div><strong>{fmt(invoice.invoice_number)}</strong><br>{fmt(labels["currency"])}: {fmt(invoice.currency)}</div></div>
<div class="warning">{fmt(labels["sourceWarning"])}</div>
<div class="parties">
<div class="box"><h2>{fmt(labels["seller"])}</h2><strong>{fmt(invoice.seller.name)}</strong><br>{"<br>".join(fmt(line) for line in invoice.seller.address_lines)}<br>{fmt(invoice.seller.vat_id)}</div>
<div class="box"><h2>{fmt(labels["buyer"])}</h2><strong>{fmt(invoice.buyer.name)}</strong><br>{"<br>".join(fmt(line) for line in invoice.buyer.address_lines)}<br>{fmt(invoice.buyer.vat_id)}</div>
</div>
<div class="box"><h2>{fmt(labels["details"])}</h2>
<table><tbody><tr><td>{fmt(labels["number"])}</td><td>{fmt(invoice.invoice_number)}</td><td>{fmt(labels["issue"])}</td><td>{fmt(invoice.issue_date)}</td><td>{fmt(labels["due"])}</td><td>{fmt(invoice.due_date)}</td></tr></tbody></table></div>
<h2>{fmt(labels["lines"])}</h2><table><thead><tr><th>#</th><th>{fmt(labels["description"])}</th><th>{fmt(labels["quantity"])}</th><th>{fmt(labels["unitPrice"])}</th><th>{fmt(labels["net"])}</th><th>{fmt(labels["tax"])}</th></tr></thead><tbody>{lines}</tbody></table>
<h2>{fmt(labels["taxes"])}</h2><table><thead><tr><th>{fmt(labels["tax"])}</th><th>%</th><th>{fmt(labels["net"])}</th><th>{fmt(labels["tax"])}</th></tr></thead><tbody>{taxes}</tbody></table>
<div class="totals"><h2>{fmt(labels["totals"])}</h2><table><tbody>
<tr><td>{fmt(labels["net"])}</td><td>{fmt(invoice.totals.net_amount)}</td></tr><tr><td>{fmt(labels["tax"])}</td><td>{fmt(invoice.totals.tax_amount)}</td></tr>
<tr><td>{fmt(labels["gross"])}</td><td>{fmt(invoice.totals.gross_amount)}</td></tr><tr><td>{fmt(labels["dueAmount"])}</td><td>{fmt(invoice.totals.amount_due)}</td></tr></tbody></table></div>
<h2>{fmt(labels["payment"])}</h2><p>IBAN: {fmt(invoice.payment.iban)}<br>BIC: {fmt(invoice.payment.bic)}<br>{fmt(invoice.payment.reference)}</p>
<h2>{fmt(labels["notes"])}</h2><ul>{notes}</ul>
{f"<h2>Additional source fields</h2><table><thead><tr><th>Field</th><th>Value</th><th>Source</th></tr></thead><tbody>{unmapped}</tbody></table>" if unmapped else ""}
</body></html>"""
    return HTML(string=html).write_pdf()
