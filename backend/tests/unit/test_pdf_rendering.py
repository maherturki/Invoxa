import asyncio
from collections.abc import Callable
from decimal import Decimal
from io import BytesIO
from typing import Any

import pytest
from conftest import read_fixture
from playwright.async_api import BrowserContext, Page, Route
from pypdf import PdfReader

from app.detection.detector import detect_invoice, parse_xml_secure
from app.formats.cii import parse_cii
from app.formats.eslog import parse_eslog
from app.formats.facturae import parse_facturae
from app.formats.fatturapa import parse_fatturapa
from app.formats.finvoice import parse_finvoice
from app.formats.isdoc import parse_isdoc
from app.formats.ksef import parse_ksef
from app.formats.ubl import parse_ubl
from app.normalization.invoice_model import (
    DocumentReference,
    InvoiceLine,
    InvoiceModel,
    MonetaryTotals,
    Party,
    Payment,
    UnmappedField,
    Withholding,
)
from app.rendering.pdf_generator import (
    LABELS,
    ChromiumPdfRenderer,
    PdfRenderError,
    generate_pdf,
    render_invoice_html,
)

pytestmark = pytest.mark.pdf


def test_facturae_parsed_model_renders_html() -> None:
    source = b"""<Facturae xmlns="http://www.facturae.es/Facturae/2014/v3.2.2/Facturae">
    <FileHeader><SchemaVersion>3.2.2</SchemaVersion></FileHeader>
    <Invoices><Invoice>
      <InvoiceHeader><InvoiceNumber>42</InvoiceNumber><InvoiceSeriesCode>F</InvoiceSeriesCode><InvoiceClass>OO</InvoiceClass></InvoiceHeader>
      <InvoiceIssueData><IssueDate>2026-12-12</IssueDate><InvoiceCurrencyCode>EUR</InvoiceCurrencyCode></InvoiceIssueData>
      <InvoiceTotals><TotalGrossAmount>100.00</TotalGrossAmount><TotalOutstandingAmount>100.00</TotalOutstandingAmount></InvoiceTotals>
      <Items><InvoiceLine><ItemDescription>Facture</ItemDescription><Quantity>1</Quantity><UnitPriceWithoutTax>100.00</UnitPriceWithoutTax><GrossAmount>100.00</GrossAmount></InvoiceLine></Items>
    </Invoice></Invoices>
    </Facturae>"""
    detection, xml = detect_invoice(source)
    invoice = parse_facturae(parse_xml_secure(xml))
    html = render_invoice_html(invoice, "en")

    assert detection.parser_adapter == "facturae"
    assert invoice.invoice_number == "F 42"
    assert "F 42" in html
    assert "Facture" in html


def test_finvoice_invoice_renders_real_pdf_html() -> None:
    source = """<Finvoice xmlns="urn:finvoice">
      <InvoiceDetails><InvoiceNumber>FI-PDF-001</InvoiceNumber><InvoiceDate>2026-12-10</InvoiceDate><InvoiceDueDate>2027-01-10</InvoiceDueDate><InvoiceCurrencyCode>EUR</InvoiceCurrencyCode></InvoiceDetails>
      <SellerPartyDetails><SellerOrganisationName>Seller Finland</SellerOrganisationName></SellerPartyDetails>
      <BuyerPartyDetails><BuyerOrganisationName>Buyer Finland</BuyerOrganisationName></BuyerPartyDetails>
      <InvoiceRow><RowIdentifier>1</RowIdentifier><ArticleName>Suomalainen palvelu — café</ArticleName><InvoicedQuantity>2</InvoicedQuantity><UnitCode>kpl</UnitCode><UnitPriceAmount>12.3400</UnitPriceAmount><RowVatExcludedAmount>24.6800</RowVatExcludedAmount><RowVatRatePercent>24</RowVatRatePercent></InvoiceRow>
      <InvoiceTotals><InvoiceTotalVatExcludedAmount>24.6800</InvoiceTotalVatExcludedAmount><InvoiceTotalVatAmount>5.9232</InvoiceTotalVatAmount><InvoiceTotalVatIncludedAmount>30.6032</InvoiceTotalVatIncludedAmount></InvoiceTotals>
    </Finvoice>""".encode("utf-8")
    detection, xml = detect_invoice(source)
    invoice = parse_finvoice(parse_xml_secure(xml))
    html = render_invoice_html(invoice, "en")
    assert detection.format == "Finvoice"
    assert "FI-PDF-001" in html
    assert "Suomalainen palvelu" in html
    assert "30.6032 EUR" in html


def test_finvoice_invoice_production_pdf_is_nonempty() -> None:
    invoice = InvoiceModel(
        invoice_number="FI-PDF-002",
        document_type="invoice",
        currency="EUR",
        seller=Party(name="Seller Finland"),
        buyer=Party(name="Buyer Finland"),
        lines=[
            InvoiceLine(
                position="1",
                description="Café and unicode",
                quantity="2",
                unit="kpl",
                unit_price=Decimal("12.3400"),
                net_amount=Decimal("24.6800"),
            )
        ],
        totals=MonetaryTotals(
            net_amount=Decimal("24.6800"),
            tax_amount=Decimal("5.9232"),
            gross_amount=Decimal("30.6032"),
            amount_due=Decimal("30.6032"),
        ),
    )
    pdf_bytes = asyncio.run(generate_pdf(invoice, "en"))
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 1000
    reader = PdfReader(BytesIO(pdf_bytes))
    assert len(reader.pages) >= 1


def test_official_eslog_invoice_renders_html() -> None:
    source = read_fixture(
        "official/eslog/e-SLOG-2.0-August-2020-invoice.xml",
        require_official=True,
    )
    detection, xml = detect_invoice(source)
    invoice = parse_eslog(parse_xml_secure(xml))
    html = render_invoice_html(invoice, "en")

    assert detection.syntax == "e-SLOG"
    assert invoice.invoice_number == "TOSL110"
    assert "TOSL110" in html


def sample_invoice() -> InvoiceModel:
    return InvoiceModel(
        document_type="invoice",
        invoice_number="INV-100",
        issue_date="2026-03-01",
        currency="EUR",
        seller=Party(name="Zoë García — München — São Paulo"),
        buyer=Party(name="Example buyer"),
        lines=[
            InvoiceLine(
                position="1",
                description="Café service — €",
                quantity="1",
                unit_price=Decimal("1234.5000"),
                net_amount=Decimal("1234.5000"),
                tax_rate=Decimal("21.00"),
                product_identifiers=["EAN:900123"],
            )
        ],
        totals=MonetaryTotals(
            net_amount=Decimal("1234.5000"),
            tax_amount=Decimal("259.2450"),
            gross_amount=Decimal("1493.7450"),
            amount_due=Decimal("1493.7450"),
        ),
        payments=[
            Payment(iban="AT123", reference="PAY-1"),
            Payment(iban="DE456", reference="PAY-2"),
        ],
        unmapped_fields=[
            UnmappedField(
                label="Extra",
                value="<source>Keep & show</source>",
                source_path="/Invoice/Extra",
            )
        ],
    )


def test_template_escapes_invoice_content_and_formats_decimals() -> None:
    invoice = sample_invoice()
    invoice.notes = [
        '<img src="https://invalid.example/pixel" onerror="alert(1)">'
        "<script>document.cookie</script>"
    ]

    html = render_invoice_html(invoice)

    assert "&lt;img" in html
    assert "&lt;script&gt;" in html
    assert '<img src="https://invalid.example/pixel"' not in html
    assert "Keep &amp; show" not in html
    assert "Unmapped source fields" not in html
    assert "1234.5000 EUR" in html
    assert "script-src 'none'" in html
    assert "connect-src 'none'" in html


def test_template_labels_correction_and_renders_preceding_invoice_reference() -> None:
    invoice = InvoiceModel(
        document_type="correction",
        source_document_type_code="384",
        correction_reason="Corrected quantity",
        correction_type_code="1",
        correction_period="2026-01",
        corrected_invoice_number="INV-CORRECTED",
        preceding_invoice_references=[
            DocumentReference(
                identifier="INV-ORIGINAL",
                reference_type="correction",
                issue_date="2026-01-02",
            )
        ],
        unmapped_fields=[
            UnmappedField(
                label="Technical",
                value="must stay out of PDF",
                source_path="/Invoice/Technical",
            )
        ],
    )

    html = render_invoice_html(invoice)

    assert ">Correction<" in html
    assert "Corrected quantity" in html
    assert "INV-CORRECTED" in html
    assert "Preceding invoice: INV-ORIGINAL" in html
    assert "must stay out of PDF" not in html


def test_fatturapa_credit_note_renders_title_and_linked_invoice_reference() -> None:
    source = read_fixture(
        "official/fatturapa/IT01234567890_FPA01.xml",
        require_official=True,
    ).replace(
        b"<TipoDocumento>TD01</TipoDocumento>",
        b"<TipoDocumento>TD04</TipoDocumento>",
    ).replace(
        b"<DatiTrasporto>",
        b"<DatiFattureCollegate><IdDocumento>INV-ORIGINAL</IdDocumento>"
        b"<Data>2016-12-01</Data></DatiFattureCollegate><DatiTrasporto>",
    )
    invoice = parse_fatturapa(parse_xml_secure(source))
    html = render_invoice_html(invoice, language="it")

    assert invoice.document_type == "credit_note"
    assert invoice.document_title == "Credit note"
    assert "<h1>Nota di credito</h1>" in html
    assert "Fattura precedente: INV-ORIGINAL" in html


def test_withholding_and_fatturapa_payment_codes_render_without_reinterpretation() -> None:
    html = render_invoice_html(
        InvoiceModel(
            currency="EUR",
            payment=Payment(method_code="MP05", amount=Decimal("10.00")),
            withholdings=[
                Withholding(
                    type_code="RT01",
                    amount=Decimal("2.00"),
                    rate=Decimal("20.00"),
                    payment_reason_code="A",
                )
            ],
        )
    )

    assert "Payment method: MP05" in html
    assert "Payment amount: 10.00 EUR" in html
    assert "Withholding type" in html
    assert "RT01" in html
    assert "Payment reason code" in html
    assert ">A</td>" in html


def test_template_labels_unknown_document_type_explicitly() -> None:
    html = render_invoice_html(InvoiceModel(document_type="unknown"))

    assert "Unknown document type" in html


def test_windows_incompatible_event_loop_has_actionable_diagnostic(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class SelectorLoop:
        pass

    monkeypatch.setattr("app.rendering.pdf_generator.sys.platform", "win32")
    monkeypatch.setattr(asyncio, "get_running_loop", lambda: SelectorLoop())
    monkeypatch.setattr(
        asyncio,
        "ProactorEventLoop",
        type("ProactorEventLoop", (), {}),
        raising=False,
    )
    renderer = ChromiumPdfRenderer(max_concurrent_jobs=1, timeout_seconds=5)

    async def start_renderer() -> None:
        await renderer.start()

    with pytest.raises(RuntimeError, match="SelectorLoop") as raised:
        asyncio.run(start_renderer())
    assert "python run_dev.py" in str(raised.value)
    assert "Uvicorn reload mode" in str(raised.value)


def test_chromium_generates_valid_unicode_pdfs_in_all_languages() -> None:
    async def render_all() -> None:
        renderer = ChromiumPdfRenderer(max_concurrent_jobs=2, timeout_seconds=30)
        try:
            await renderer.start()
            browser = renderer._browser
            for language, labels in LABELS.items():
                pdf = await renderer.render(sample_invoice(), language)
                reader = PdfReader(BytesIO(pdf))
                assert pdf.startswith(b"%PDF-")
                assert len(reader.pages) >= 1
                assert round(reader.pages[0].mediabox.width) == 595
                assert round(reader.pages[0].mediabox.height) == 842
                text = "\n".join(page.extract_text() for page in reader.pages)
                assert labels["invoice"] in text
                assert "Zoë García" in text
                assert "Café service" in text
                assert "900123" in text
                assert "AT123" in text
                assert "DE456" in text
                assert "Keep & show" not in text
                assert "1234.5000 EUR" in text
                assert f"{len(reader.pages)} / {len(reader.pages)}" in text
            assert renderer._browser is browser
        finally:
            await renderer.close()
        assert renderer._browser is None
        assert renderer._playwright is None

    asyncio.run(render_all())


def test_chromium_paginates_long_invoice_tables() -> None:
    invoice = sample_invoice()
    invoice.lines = [
        InvoiceLine(
            position=f"{index:03d}",
            description=(
                f"Long source row {index}: "
                + "A long source description that must wrap across "
                "the printable invoice table. " * 4
            ),
            quantity="1",
            unit_price=Decimal("10.00"),
            net_amount=Decimal("10.00"),
        )
        for index in range(1, 81)
    ]

    async def render_large_invoice() -> None:
        renderer = ChromiumPdfRenderer(max_concurrent_jobs=1, timeout_seconds=30)
        try:
            pdf = await renderer.render(invoice, "en")
        finally:
            await renderer.close()
        reader = PdfReader(BytesIO(pdf))
        assert len(reader.pages) > 1
        page_texts = [page.extract_text() for page in reader.pages]
        text = "\n".join(page_texts)
        assert "001" in text
        assert "080" in text
        assert "Long source row 80" in text
        assert "Description" in page_texts[1]
        assert f"{len(page_texts)} / {len(page_texts)}" in page_texts[-1]

    asyncio.run(render_large_invoice())


@pytest.mark.parametrize(
    ("fixture_path", "parser_name", "expected_values"),
    [
        (
            "official/ubl/en16931-ubl-example1.xml",
            "ubl",
            ("12115118", "EUR"),
        ),
        (
            "official/cii/en16931-cii-example1.xml",
            "cii",
            ("TOSL108", "NOK"),
        ),
        (
            "official/fatturapa/IT01234567890_FPA01.xml",
            "fatturapa",
            ("123", "EUR"),
        ),
        (
            "official/fatturapa/IT01234567890_FPR01.xml",
            "fatturapa",
            ("123", "EUR"),
        ),
    ],
)
def test_official_fixture_pdf_values(
    fixture_path: str,
    parser_name: str,
    expected_values: tuple[str, str],
) -> None:
    fixture = read_fixture(fixture_path, require_official=True)
    detection, xml = detect_invoice(fixture)
    parser = {
        "ubl": parse_ubl,
        "cii": parse_cii,
        "fatturapa": parse_fatturapa,
    }[parser_name]
    invoice = parser(parse_xml_secure(xml))

    async def render_fixture() -> bytes:
        renderer = ChromiumPdfRenderer(max_concurrent_jobs=1, timeout_seconds=30)
        try:
            return await renderer.render(invoice, "en")
        finally:
            await renderer.close()

    pdf = asyncio.run(render_fixture())
    reader = PdfReader(BytesIO(pdf))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)

    assert pdf.startswith(b"%PDF-")
    assert detection.recognized_syntax is True
    assert expected_values[0] in text
    assert expected_values[1] in text


@pytest.mark.parametrize(
    ("fixture_path", "parser_name", "require_official", "expected_values"),
    [
        (
            "official/ksef/FA3-1-0E-positive.xml",
            "ksef",
            True,
            ("PLN",),
        ),
        (
            "official/eslog/e-SLOG-2.0-August-2020-invoice.xml",
            "eslog",
            True,
            ("TOSL110",),
        ),
        (
            "synthetic/isdoc/ISDOC-6.0.2-synthetic-credit-note.xml",
            "isdoc",
            False,
            ("Credit",),
        ),
        (
            "synthetic/eslog/e-SLOG-2.0-synthetic-invoice.xml",
            "eslog",
            False,
            ("EUR",),
        ),
        (
            "synthetic/fatturapa",
            "fatturapa",
            False,
            ("EUR",),
        ),
    ],
)
def test_cross_format_rendering_matrix(
    fixture_path: str,
    parser_name: str,
    require_official: bool,
    expected_values: tuple[str, ...],
) -> None:
    if fixture_path == "synthetic/fatturapa":
        source = read_fixture(
            "official/fatturapa/IT01234567890_FPA01.xml",
            require_official=True,
        )
    else:
        source = read_fixture(fixture_path, require_official=require_official)
    detection, xml = detect_invoice(source)
    parser = {
        "eslog": parse_eslog,
        "facturae": parse_facturae,
        "fatturapa": parse_fatturapa,
        "isdoc": parse_isdoc,
        "ksef": parse_ksef,
    }[parser_name]
    invoice = parser(parse_xml_secure(xml))

    async def render_fixture() -> bytes:
        renderer = ChromiumPdfRenderer(max_concurrent_jobs=1, timeout_seconds=30)
        try:
            return await renderer.render(invoice, "en")
        finally:
            await renderer.close()

    pdf = asyncio.run(render_fixture())
    reader = PdfReader(BytesIO(pdf))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)

    assert pdf.startswith(b"%PDF-")
    assert detection.recognized_syntax is True
    assert len(reader.pages) >= 1
    for expected in expected_values:
        assert expected in text


def test_chromium_limits_concurrent_render_jobs() -> None:
    async def render_concurrently() -> None:
        renderer = ChromiumPdfRenderer(max_concurrent_jobs=2, timeout_seconds=30)
        try:
            results = await asyncio.gather(
                *(renderer.render(sample_invoice(), "en") for _ in range(4))
            )
        finally:
            await renderer.close()
        assert all(pdf.startswith(b"%PDF-") for pdf in results)

    asyncio.run(render_concurrently())


def test_chromium_aborts_external_requests(monkeypatch: pytest.MonkeyPatch) -> None:
    handlers: list[Callable[[Route], Any]] = []
    original_route = BrowserContext.route

    async def record_route(
        context: BrowserContext,
        url: str,
        handler: Callable[[Route], Any],
        **kwargs: Any,
    ) -> None:
        if url == "**/*":
            handlers.append(handler)
        await original_route(context, url, handler, **kwargs)

    class RouteStub:
        aborted = False

        async def abort(self) -> None:
            self.aborted = True

    monkeypatch.setattr(BrowserContext, "route", record_route)

    async def verify_request_blocking() -> None:
        renderer = ChromiumPdfRenderer(max_concurrent_jobs=1, timeout_seconds=30)
        try:
            await renderer.render(sample_invoice(), "en")
        finally:
            await renderer.close()
        assert handlers
        route = RouteStub()
        await handlers[0](route)
        assert route.aborted

    asyncio.run(verify_request_blocking())


def test_render_timeout_closes_context_and_browser(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def slow_pdf(_page: Page, **_kwargs: object) -> bytes:
        await asyncio.sleep(1)
        return b"%PDF-"

    monkeypatch.setattr(Page, "pdf", slow_pdf)

    async def render_with_timeout() -> None:
        renderer = ChromiumPdfRenderer(max_concurrent_jobs=1, timeout_seconds=0.5)
        with pytest.raises(PdfRenderError, match="timed out") as raised:
            await renderer.render(sample_invoice(), "en")
        assert raised.value.timed_out
        await renderer.close()
        assert renderer._browser is None

    asyncio.run(render_with_timeout())


def test_render_failure_is_reported_and_browser_is_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fail_pdf(_page: Page, **_kwargs: object) -> bytes:
        raise RuntimeError("internal browser error")

    monkeypatch.setattr(Page, "pdf", fail_pdf)

    async def render_with_failure() -> None:
        renderer = ChromiumPdfRenderer(max_concurrent_jobs=1, timeout_seconds=5)
        with pytest.raises(PdfRenderError, match="rendering failed"):
            await renderer.render(sample_invoice(), "en")
        await renderer.close()
        assert renderer._browser is None

    asyncio.run(render_with_failure())
