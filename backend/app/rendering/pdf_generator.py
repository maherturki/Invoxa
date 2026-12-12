import asyncio
import logging
import sys
from decimal import Decimal
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.async_api import (
    Browser,
    BrowserContext,
    Page,
    Playwright,
    async_playwright,
)
from playwright.async_api import (
    Error as PlaywrightError,
)

from app.core.config import settings
from app.normalization.invoice_model import InvoiceModel

TEMPLATE_DIRECTORY = Path(__file__).parent / "templates"
logger = logging.getLogger(__name__)


def _ensure_windows_proactor_loop() -> None:
    if sys.platform != "win32":
        return
    loop = asyncio.get_running_loop()
    proactor_event_loop = getattr(asyncio, "ProactorEventLoop", None)
    if proactor_event_loop is not None and isinstance(loop, proactor_event_loop):
        return
    loop_class = f"{type(loop).__module__}.{type(loop).__qualname__}"
    raise RuntimeError(
        "Playwright requires a Windows Proactor event loop for asynchronous "
        f"subprocess support; the active event loop is {loop_class}. Start the "
        "backend with `python run_dev.py` from the backend directory. Uvicorn "
        "reload mode selects an incompatible Windows Selector event loop."
    )


LABELS: dict[str, dict[str, str]] = {
    "en": {
        "invoice": "Invoice",
        "creditNote": "Credit note",
        "debitNote": "Debit note",
        "correction": "Correction",
        "cancellation": "Cancellation",
        "reversal": "Reversal",
        "proforma": "Pro forma invoice",
        "advance": "Advance invoice",
        "selfBilled": "Self-billed invoice",
        "otherDocument": "Other document",
        "unknownDocument": "Unknown document type",
        "delivery": "Delivery details",
        "precedingInvoice": "Preceding invoice",
        "correctionReason": "Correction reason",
        "correctionType": "Correction type",
        "correctionPeriod": "Correction period",
        "correctedInvoiceNumber": "Corrected invoice number",
        "seller": "Seller",
        "buyer": "Buyer",
        "details": "Invoice details",
        "number": "Invoice number",
        "issue": "Issue date",
        "due": "Due date",
        "lines": "Invoice lines",
        "description": "Description",
        "quantity": "Quantity",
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
        "taxId": "Tax ID",
        "vatId": "VAT ID",
        "purchaseOrder": "Purchase order",
        "contract": "Contract reference",
        "noLineData": "No line details were mapped from the source.",
        "category": "Category",
        "taxRate": "Rate",
        "taxable": "Taxable amount",
        "taxAmount": "Tax amount",
        "withholdings": "Withholding",
        "withholdingType": "Withholding type",
        "withholdingRate": "Withholding rate",
        "paymentReason": "Payment reason code",
        "productIdentifiers": "Product identifiers",
        "adjustments": "Discounts and charges",
        "type": "Type",
        "discount": "Discount",
        "charge": "Charge",
        "iban": "IBAN",
        "bic": "BIC",
        "paymentReference": "Payment reference",
        "paymentMethod": "Payment method",
        "paymentAmount": "Payment amount",
        "paymentTerms": "Payment terms",
        "reference": "Reference",
        "supportingDocument": "Supporting document",
        "unmapped": "Unmapped source fields",
        "unmappedWarning": "These source fields could not be mapped to a standard invoice field and are shown without reinterpretation.",
        "field": "Field",
        "value": "Source value",
        "source": "Source location",
    },
    "fr": {
        "invoice": "Facture",
        "creditNote": "Avoir",
        "debitNote": "Note de débit",
        "correction": "Correction",
        "cancellation": "Annulation",
        "reversal": "Annulation",
        "proforma": "Facture pro forma",
        "advance": "Facture d’acompte",
        "selfBilled": "Facture auto-émise",
        "otherDocument": "Autre document",
        "unknownDocument": "Type de document inconnu",
        "delivery": "Détails de livraison",
        "precedingInvoice": "Facture précédente",
        "correctionReason": "Motif de correction",
        "correctionType": "Type de correction",
        "correctionPeriod": "Période de correction",
        "correctedInvoiceNumber": "Numéro de facture corrigée",
        "seller": "Vendeur",
        "buyer": "Acheteur",
        "details": "Détails de la facture",
        "number": "Numéro de facture",
        "issue": "Date d’émission",
        "due": "Date d’échéance",
        "lines": "Lignes de facture",
        "description": "Description",
        "quantity": "Quantité",
        "unitPrice": "Prix unitaire",
        "net": "Montant net",
        "tax": "Taxe",
        "taxes": "Ventilation des taxes",
        "totals": "Totaux",
        "gross": "Montant brut",
        "dueAmount": "Montant dû",
        "payment": "Informations de paiement",
        "notes": "Notes et références",
        "currency": "Devise",
        "taxId": "Identifiant fiscal",
        "vatId": "N° TVA",
        "purchaseOrder": "Bon de commande",
        "contract": "Référence du contrat",
        "noLineData": "Aucun détail de ligne n’a été associé à la source.",
        "category": "Catégorie",
        "taxRate": "Taux",
        "taxable": "Base imposable",
        "taxAmount": "Montant de la taxe",
        "withholdings": "Retenue",
        "withholdingType": "Type de retenue",
        "withholdingRate": "Taux de retenue",
        "paymentReason": "Code motif de paiement",
        "productIdentifiers": "Identifiants produit",
        "adjustments": "Réductions et frais",
        "type": "Type",
        "discount": "Réduction",
        "charge": "Frais",
        "iban": "IBAN",
        "bic": "BIC",
        "paymentReference": "Référence de paiement",
        "paymentMethod": "Mode de paiement",
        "paymentAmount": "Montant du paiement",
        "paymentTerms": "Conditions de paiement",
        "reference": "Référence",
        "supportingDocument": "Document justificatif",
        "unmapped": "Champs source non associés",
        "unmappedWarning": "Ces champs n’ont pas pu être associés à un champ standard et sont reproduits sans interprétation.",
        "field": "Champ",
        "value": "Valeur source",
        "source": "Emplacement source",
    },
    "de": {
        "invoice": "Rechnung",
        "creditNote": "Gutschrift",
        "debitNote": "Lastschrift",
        "correction": "Korrektur",
        "cancellation": "Stornierung",
        "reversal": "Rücknahme",
        "proforma": "Pro-forma-Rechnung",
        "advance": "Abschlagsrechnung",
        "selfBilled": "Gutschrift im Gutschriftverfahren",
        "otherDocument": "Sonstiges Dokument",
        "unknownDocument": "Unbekannter Dokumenttyp",
        "delivery": "Lieferdetails",
        "precedingInvoice": "Vorherige Rechnung",
        "correctionReason": "Korrekturgrund",
        "correctionType": "Korrekturtyp",
        "correctionPeriod": "Korrekturzeitraum",
        "correctedInvoiceNumber": "Korrigierte Rechnungsnummer",
        "seller": "Verkäufer",
        "buyer": "Käufer",
        "details": "Rechnungsdetails",
        "number": "Rechnungsnummer",
        "issue": "Ausstellungsdatum",
        "due": "Fälligkeitsdatum",
        "lines": "Rechnungspositionen",
        "description": "Beschreibung",
        "quantity": "Menge",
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
        "taxId": "Steuer-ID",
        "vatId": "USt-IdNr.",
        "purchaseOrder": "Bestellnummer",
        "contract": "Vertragsreferenz",
        "noLineData": "Es wurden keine Positionsdetails aus der Quelle zugeordnet.",
        "category": "Kategorie",
        "taxRate": "Steuersatz",
        "taxable": "Steuerbemessungsgrundlage",
        "taxAmount": "Steuerbetrag",
        "withholdings": "Einbehalte",
        "withholdingType": "Einbehaltsart",
        "withholdingRate": "Einbehaltssatz",
        "paymentReason": "Zahlungsgrundcode",
        "productIdentifiers": "Produktkennungen",
        "adjustments": "Nachlässe und Gebühren",
        "type": "Typ",
        "discount": "Nachlass",
        "charge": "Gebühr",
        "iban": "IBAN",
        "bic": "BIC",
        "paymentReference": "Zahlungsreferenz",
        "paymentMethod": "Zahlungsart",
        "paymentAmount": "Zahlungsbetrag",
        "paymentTerms": "Zahlungsbedingungen",
        "reference": "Referenz",
        "supportingDocument": "Beleg",
        "unmapped": "Nicht zugeordnete Quellfelder",
        "unmappedWarning": "Diese Quellfelder wurden keinem Standardfeld zugeordnet und ohne Interpretation übernommen.",
        "field": "Feld",
        "value": "Quellwert",
        "source": "Quellposition",
    },
    "it": {
        "invoice": "Fattura",
        "creditNote": "Nota di credito",
        "debitNote": "Nota di debito",
        "correction": "Documento di rettifica",
        "cancellation": "Annullamento",
        "reversal": "Storno",
        "proforma": "Fattura pro forma",
        "advance": "Fattura di acconto",
        "selfBilled": "Autofattura",
        "otherDocument": "Altro documento",
        "unknownDocument": "Tipo di documento sconosciuto",
        "delivery": "Dettagli di consegna",
        "precedingInvoice": "Fattura precedente",
        "correctionReason": "Motivo della rettifica",
        "correctionType": "Tipo di rettifica",
        "correctionPeriod": "Periodo di rettifica",
        "correctedInvoiceNumber": "Numero della fattura rettificata",
        "seller": "Venditore",
        "buyer": "Acquirente",
        "details": "Dettagli fattura",
        "number": "Numero fattura",
        "issue": "Data emissione",
        "due": "Data di scadenza",
        "lines": "Righe fattura",
        "description": "Descrizione",
        "quantity": "Quantità",
        "unitPrice": "Prezzo unitario",
        "net": "Importo netto",
        "tax": "Imposta",
        "taxes": "Dettaglio imposte",
        "totals": "Totali",
        "gross": "Importo lordo",
        "dueAmount": "Importo dovuto",
        "payment": "Informazioni di pagamento",
        "notes": "Note e riferimenti",
        "currency": "Valuta",
        "taxId": "Codice fiscale",
        "vatId": "Partita IVA",
        "purchaseOrder": "Ordine di acquisto",
        "contract": "Riferimento contratto",
        "noLineData": "Nessun dettaglio riga è stato associato dalla fonte.",
        "category": "Categoria",
        "taxRate": "Aliquota",
        "taxable": "Imponibile",
        "taxAmount": "Importo imposta",
        "withholdings": "Ritenuta",
        "withholdingType": "Tipo ritenuta",
        "withholdingRate": "Aliquota ritenuta",
        "paymentReason": "Codice causale pagamento",
        "productIdentifiers": "Identificativi prodotto",
        "adjustments": "Sconti e addebiti",
        "type": "Tipo",
        "discount": "Sconto",
        "charge": "Addebito",
        "iban": "IBAN",
        "bic": "BIC",
        "paymentReference": "Riferimento pagamento",
        "paymentMethod": "Modalità di pagamento",
        "paymentAmount": "Importo pagamento",
        "paymentTerms": "Termini di pagamento",
        "reference": "Riferimento",
        "supportingDocument": "Documento di supporto",
        "unmapped": "Campi sorgente non associati",
        "unmappedWarning": "Questi campi sorgente non sono stati associati a campi standard e sono riportati senza reinterpretazione.",
        "field": "Campo",
        "value": "Valore sorgente",
        "source": "Posizione sorgente",
    },
    "nl": {
        "invoice": "Factuur",
        "creditNote": "Creditnota",
        "debitNote": "Debetnota",
        "correction": "Correctie",
        "cancellation": "Annulering",
        "reversal": "Terugboeking",
        "proforma": "Proformafactuur",
        "advance": "Voorschotfactuur",
        "selfBilled": "Self-billingfactuur",
        "otherDocument": "Overig document",
        "unknownDocument": "Onbekend documenttype",
        "delivery": "Bezorggegevens",
        "precedingInvoice": "Vorige factuur",
        "correctionReason": "Reden van correctie",
        "correctionType": "Correctietype",
        "correctionPeriod": "Correctieperiode",
        "correctedInvoiceNumber": "Gecorrigeerd factuurnummer",
        "seller": "Verkoper",
        "buyer": "Koper",
        "details": "Factuurgegevens",
        "number": "Factuurnummer",
        "issue": "Uitgiftedatum",
        "due": "Vervaldatum",
        "lines": "Factuurregels",
        "description": "Omschrijving",
        "quantity": "Aantal",
        "unitPrice": "Eenheidsprijs",
        "net": "Netto bedrag",
        "tax": "Belasting",
        "taxes": "Belastingoverzicht",
        "totals": "Totalen",
        "gross": "Brutobedrag",
        "dueAmount": "Te betalen bedrag",
        "payment": "Betalingsgegevens",
        "notes": "Notities en referenties",
        "currency": "Valuta",
        "taxId": "Fiscaal nummer",
        "vatId": "Btw-nummer",
        "purchaseOrder": "Bestelnummer",
        "contract": "Contractreferentie",
        "noLineData": "Er zijn geen regelgegevens uit de bron gekoppeld.",
        "category": "Categorie",
        "taxRate": "Tarief",
        "taxable": "Belastbaar bedrag",
        "taxAmount": "Belastingbedrag",
        "withholdings": "Inhouding",
        "withholdingType": "Type inhouding",
        "withholdingRate": "Inhoudingspercentage",
        "paymentReason": "Code betalingsreden",
        "productIdentifiers": "Productidentificaties",
        "adjustments": "Kortingen en toeslagen",
        "type": "Type",
        "discount": "Korting",
        "charge": "Toeslag",
        "iban": "IBAN",
        "bic": "BIC",
        "paymentReference": "Betalingskenmerk",
        "paymentMethod": "Betaalmethode",
        "paymentAmount": "Betaalbedrag",
        "paymentTerms": "Betalingsvoorwaarden",
        "reference": "Referentie",
        "supportingDocument": "Ondersteunend document",
        "unmapped": "Niet-gekoppelde bronvelden",
        "unmappedWarning": "Deze bronvelden konden niet aan standaardvelden worden gekoppeld en worden ongewijzigd weergegeven.",
        "field": "Veld",
        "value": "Bronwaarde",
        "source": "Bronlocatie",
    },
}

LABELS["ro"] = dict(LABELS["en"])
LABELS["ro"].update(
    {
        "invoice": "Factură",
        "creditNote": "Notă de credit",
        "debitNote": "Notă de debit",
        "correction": "Corecție",
        "cancellation": "Anulare",
        "reversal": "Stornare",
        "seller": "Vânzător",
        "buyer": "Cumpărător",
        "details": "Detalii factură",
        "number": "Numărul facturii",
        "issue": "Data emiterii",
        "due": "Data scadenței",
        "lines": "Linii factură",
        "description": "Descriere",
        "quantity": "Cantitate",
        "unitPrice": "Preț unitar",
        "net": "Valoare netă",
        "tax": "TVA",
        "taxes": "Defalcare TVA",
        "totals": "Totaluri",
        "gross": "Valoare brută",
        "dueAmount": "Sumă de plată",
        "payment": "Informații de plată",
        "notes": "Note și referințe",
        "currency": "Monedă",
        "taxId": "Cod fiscal",
        "vatId": "Cod TVA",
        "precedingInvoice": "Factură precedentă",
        "purchaseOrder": "Comandă",
        "contract": "Referință contract",
    }
)

LABELS["hr"] = dict(LABELS["en"])
LABELS["hr"].update(
    {
        "invoice": "Račun",
        "creditNote": "Kreditni račun",
        "debitNote": "Dugovni račun",
        "correction": "Ispravak",
        "cancellation": "Storno",
        "reversal": "Storniranje",
        "seller": "Izdavatelj",
        "buyer": "Kupac",
        "details": "Podaci o računu",
        "number": "Broj računa",
        "issue": "Datum izdavanja",
        "due": "Datum dospijeća",
        "lines": "Stavke računa",
        "description": "Opis",
        "quantity": "Količina",
        "unitPrice": "Jedinična cijena",
        "net": "Neto iznos",
        "tax": "Porez",
        "taxes": "Razrada poreza",
        "totals": "Ukupno",
        "gross": "Bruto iznos",
        "dueAmount": "Iznos za naplatu",
        "payment": "Podaci o plaćanju",
        "notes": "Napomene i reference",
        "currency": "Valuta",
        "taxId": "Porezni broj",
        "vatId": "PDV ID",
        "precedingInvoice": "Prethodni račun",
        "purchaseOrder": "Narudžbenica",
        "contract": "Referenca ugovora",
    }
)

TEMPLATE_ENV = Environment(
    loader=FileSystemLoader(TEMPLATE_DIRECTORY),
    autoescape=select_autoescape(("html", "xml")),
)


def format_amount(value: Decimal | None) -> str:
    return format(value, "f") if value is not None else ""


def format_money(value: Decimal | None, currency: str | None = None) -> str:
    amount = format_amount(value)
    return f"{amount} {currency}" if amount and currency else amount


TEMPLATE_ENV.filters["amount"] = format_amount
TEMPLATE_ENV.filters["money"] = format_money


def render_invoice_html(invoice: InvoiceModel, language: str = "en") -> str:
    if language not in LABELS:
        raise ValueError("Unsupported PDF presentation language.")
    template = TEMPLATE_ENV.get_template("invoice.html")
    labels = dict(LABELS[language])
    document_type_labels = {
        "invoice": "invoice",
        "credit_note": "creditNote",
        "debit_note": "debitNote",
        "correction": "correction",
        "cancellation": "cancellation",
        "reversal": "reversal",
        "proforma": "proforma",
        "advance": "advance",
        "self_billed": "selfBilled",
        "other": "otherDocument",
        "unknown": "unknownDocument",
    }
    labels["invoice"] = labels[
        document_type_labels.get(invoice.document_type, "invoice")
    ]
    return template.render(
        invoice=invoice.model_dump(mode="python"),
        labels=labels,
        language=language,
        margin_mm=settings.pdf_page_margin_mm,
    )


class PdfRenderError(RuntimeError):
    def __init__(self, message: str, *, timed_out: bool = False) -> None:
        super().__init__(message)
        self.timed_out = timed_out


class ChromiumPdfRenderer:
    def __init__(self, max_concurrent_jobs: int, timeout_seconds: float) -> None:
        self._semaphore = asyncio.Semaphore(max_concurrent_jobs)
        self.timeout_seconds = timeout_seconds
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._lifecycle_lock = asyncio.Lock()

    async def start(self) -> None:
        _ensure_windows_proactor_loop()
        async with self._lifecycle_lock:
            if self._browser is not None and self._browser.is_connected():
                return
            if self._playwright is None:
                self._playwright = await async_playwright().start()
            try:
                self._browser = await self._playwright.chromium.launch(headless=True)
            except Exception as exc:
                playwright, self._playwright = self._playwright, None
                if playwright is not None:
                    await playwright.stop()
                raise PdfRenderError(
                    "Chromium is unavailable. Install it with "
                    "`python -m playwright install chromium`."
                ) from exc

    async def close(self) -> None:
        async with self._lifecycle_lock:
            browser, self._browser = self._browser, None
            playwright, self._playwright = self._playwright, None
            try:
                if browser is not None:
                    await browser.close()
            finally:
                if playwright is not None:
                    await playwright.stop()

    async def render(self, invoice: InvoiceModel, language: str) -> bytes:
        async with self._semaphore:
            await self.start()
            browser = self._browser
            if browser is None:
                raise PdfRenderError("PDF rendering is unavailable.")
            context: BrowserContext | None = None
            page: Page | None = None
            try:
                context = await browser.new_context(
                    java_script_enabled=False,
                    service_workers="block",
                    accept_downloads=False,
                )
                await context.route("**/*", lambda route: route.abort())
                page = await context.new_page()
                page.set_default_timeout(int(self.timeout_seconds * 1000))
                html = render_invoice_html(invoice, language)
                await asyncio.wait_for(
                    page.set_content(
                        html,
                        wait_until="load",
                        timeout=int(self.timeout_seconds * 1000),
                    ),
                    timeout=self.timeout_seconds,
                )
                pdf_bytes = await asyncio.wait_for(
                    page.pdf(
                        format="A4",
                        print_background=True,
                        prefer_css_page_size=True,
                        display_header_footer=True,
                        header_template="<div></div>",
                        margin={
                            "top": f"{settings.pdf_page_margin_mm}mm",
                            "right": f"{settings.pdf_page_margin_mm}mm",
                            "bottom": f"{settings.pdf_page_margin_mm}mm",
                            "left": f"{settings.pdf_page_margin_mm}mm",
                        },
                        footer_template=(
                            '<div style="width:100%;margin:0 16mm;color:#65736D;'
                            'font:8px Arial,sans-serif;text-align:center">'
                            '<span class="pageNumber"></span> / '
                            '<span class="totalPages"></span></div>'
                        ),
                    ),
                    timeout=self.timeout_seconds,
                )
                if not pdf_bytes.startswith(b"%PDF-"):
                    raise PdfRenderError("Chromium returned invalid PDF data.")
                return pdf_bytes
            except asyncio.TimeoutError as exc:
                if page is not None:
                    try:
                        await page.close()
                    except PlaywrightError:
                        logger.warning("Failed to close a timed-out Chromium page.")
                raise PdfRenderError(
                    "PDF rendering timed out.", timed_out=True
                ) from exc
            except PdfRenderError:
                raise
            except Exception as exc:
                if self._browser is not None and not self._browser.is_connected():
                    self._browser = None
                raise PdfRenderError("PDF rendering failed.") from exc
            finally:
                if context is not None:
                    try:
                        await context.close()
                    except PlaywrightError:
                        logger.warning("Failed to close an isolated Chromium context.")


pdf_renderer = ChromiumPdfRenderer(
    max_concurrent_jobs=settings.pdf_max_concurrent_jobs,
    timeout_seconds=settings.pdf_render_timeout_seconds,
)


async def generate_pdf(invoice: InvoiceModel, language: str = "en") -> bytes:
    return await pdf_renderer.render(invoice, language)
