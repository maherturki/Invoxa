import asyncio
import hashlib
import json
import subprocess
import xml.etree.ElementTree as ElementTree
from dataclasses import dataclass
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from typing import Callable

from pypdf import PdfReader

from app.detection.detector import detect_invoice, parse_xml_secure
from app.formats.cii import parse_cii
from app.formats.eslog import parse_eslog
from app.formats.facturae import parse_facturae
from app.formats.fatturapa import parse_fatturapa
from app.formats.isdoc import parse_isdoc
from app.formats.ksef import parse_ksef
from app.formats.ubl import parse_ubl
from app.normalization.invoice_model import (
    InvoiceLine,
    InvoiceModel,
    MonetaryTotals,
    Party,
)
from app.pdfa3 import generate_pdfa3
from app.rendering.pdf_generator import ChromiumPdfRenderer

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parent
FIXTURES = BACKEND / "tests" / "fixtures"
VERAPDF = BACKEND / "scripts" / "verapdf.bat"
OUTPUT = BACKEND / "tests" / "artifacts" / "verapdf"
PARSERS: dict[str, Callable] = {
    "cii": parse_cii,
    "eslog": parse_eslog,
    "facturae": parse_facturae,
    "fatturapa": parse_fatturapa,
    "isdoc": parse_isdoc,
    "ksef": parse_ksef,
    "ubl": parse_ubl,
}


@dataclass(frozen=True)
class PdfCase:
    name: str
    invoice: InvoiceModel
    source_xml: bytes
    language: str = "en"
    requires_multiple_pages: bool = False
    expected_text: tuple[str, ...] = ()


def _fixture_case(
    name: str,
    fixture: str,
    expected_document_type: str | None = None,
) -> PdfCase:
    source = (FIXTURES / fixture).read_bytes()
    case = _xml_case(name, source)
    if (
        expected_document_type is not None
        and case.invoice.document_type != expected_document_type
    ):
        raise RuntimeError(
            f"{name}: expected document type {expected_document_type}, "
            f"got {case.invoice.document_type}"
        )
    return case


def _xml_case(name: str, source: bytes) -> PdfCase:
    detection, xml = detect_invoice(source)
    if not detection.recognized_syntax:
        raise RuntimeError(f"{name}: invoice syntax was not recognized")
    parser = PARSERS.get(detection.parser_adapter or "")
    if parser is None:
        raise RuntimeError(
            f"{name}: no parser is registered for "
            f"{detection.parser_adapter or 'the detected format'}"
        )
    invoice = parser(parse_xml_secure(xml))
    return PdfCase(name=name, invoice=invoice, source_xml=xml)


def _facturae_case() -> PdfCase:
    source = b"""<Facturae xmlns="http://www.facturae.es/Facturae/2014/v3.2.2/Facturae">
    <FileHeader><SchemaVersion>3.2.2</SchemaVersion></FileHeader>
    <Invoices><Invoice>
      <InvoiceHeader><InvoiceNumber>42</InvoiceNumber><InvoiceSeriesCode>F</InvoiceSeriesCode><InvoiceClass>OO</InvoiceClass></InvoiceHeader>
      <InvoiceIssueData><IssueDate>2026-12-12</IssueDate><InvoiceCurrencyCode>EUR</InvoiceCurrencyCode></InvoiceIssueData>
      <InvoiceTotals><TotalGrossAmount>100.00</TotalGrossAmount><TotalOutstandingAmount>100.00</TotalOutstandingAmount></InvoiceTotals>
      <Items><InvoiceLine><ItemDescription>Facture</ItemDescription><Quantity>1</Quantity><UnitPriceWithoutTax>100.00</UnitPriceWithoutTax><GrossAmount>100.00</GrossAmount></InvoiceLine></Items>
    </Invoice></Invoices>
    </Facturae>"""
    return _xml_case("facturae-invoice", source)


def _synthetic_case(
    name: str,
    *,
    line_count: int,
    description: str,
    language: str = "en",
    requires_multiple_pages: bool = False,
) -> PdfCase:
    unicode_text = "Zoë García — München — São Paulo; Café service — €"
    seller_name = unicode_text if name == "unicode-multilingual" else "INVOXA Test Seller"
    lines = [
        InvoiceLine(
            position=str(index),
            description=f"{description} {index}",
            quantity="1",
            unit_price=Decimal("10.00"),
            net_amount=Decimal("10.00"),
        )
        for index in range(1, line_count + 1)
    ]
    net_total = Decimal("10.00") * line_count
    invoice = InvoiceModel(
        document_type="invoice",
        invoice_number=f"PDF-A3-{name}",
        issue_date="2026-03-01",
        currency="EUR",
        seller=Party(name=seller_name),
        buyer=Party(name="INVOXA Test Buyer"),
        lines=lines,
        totals=MonetaryTotals(
            net_amount=net_total,
            tax_amount=Decimal("0.00"),
            gross_amount=net_total,
            amount_due=net_total,
        ),
    )
    xml_lines = "".join(
        f"<InvoiceLine><ID>{index}</ID><Description>{description} {index}</Description>"
        "<NetAmount currencyID=\"EUR\">10.00</NetAmount></InvoiceLine>"
        for index in range(1, line_count + 1)
    )
    source_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<Invoice><ID>PDF-A3-{name}</ID><Seller>{seller_name}</Seller>'
        f"<InvoiceLines>{xml_lines}</InvoiceLines></Invoice>"
    ).encode("utf-8")
    return PdfCase(
        name=name,
        invoice=invoice,
        source_xml=source_xml,
        language=language,
        requires_multiple_pages=requires_multiple_pages,
        expected_text=(
            ("Zoë García", "München", "São Paulo", "Café", "€")
            if name == "unicode-multilingual"
            else ()
        ),
    )


def _matrix_cases() -> list[PdfCase]:
    cases = [
        _fixture_case("ubl-invoice", "official/ubl/en16931-ubl-example1.xml"),
        _fixture_case("cii-invoice", "official/cii/en16931-cii-example1.xml"),
        _fixture_case(
            "fatturapa-invoice",
            "official/fatturapa/IT01234567890_FPA01.xml",
        ),
        _fixture_case("ksef-invoice", "official/ksef/FA3-1-0E-positive.xml"),
        _fixture_case(
            "isdoc-invoice",
            "synthetic/isdoc/ISDOC-6.0.2-synthetic-invoice.xml",
        ),
        _fixture_case(
            "eslog-invoice",
            "official/eslog/e-SLOG-2.0-August-2020-invoice.xml",
        ),
        _facturae_case(),
        _fixture_case(
            "credit-note",
            "official/peppol/peppol-bis-3.1.0-creditnote.xml",
            expected_document_type="credit_note",
        ),
        _synthetic_case(
            "multi-page",
            line_count=45,
            description="Multi-page invoice line with a long description",
            requires_multiple_pages=True,
        ),
        _synthetic_case(
            "unicode-multilingual",
            line_count=1,
            description="Café service — €",
            language="fr",
        ),
        _synthetic_case(
            "large-80-lines",
            line_count=80,
            description="Large invoice line",
            requires_multiple_pages=True,
        ),
    ]
    return cases


def _validation_report(report_xml: bytes) -> tuple[bool, str | None]:
    root = ElementTree.fromstring(report_xml)
    reports = [
        node
        for node in root.iter()
        if node.tag.rsplit("}", 1)[-1] == "validationReport"
    ]
    if len(reports) != 1:
        raise RuntimeError(
            f"veraPDF returned {len(reports)} validation reports; expected exactly one"
        )
    report = reports[0]
    profile = report.attrib.get("profileName")
    compliant = report.attrib.get("isCompliant", "").casefold() == "true"
    return compliant, profile


async def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    renderer = ChromiumPdfRenderer(max_concurrent_jobs=1, timeout_seconds=60)
    results: list[dict[str, object]] = []
    try:
        for case in _matrix_cases():
            ordinary_pdf = await renderer.render(case.invoice, case.language)
            pdfa = generate_pdfa3(
                ordinary_pdf,
                case.source_xml,
                f"{case.name}.xml",
            )
            pdf_path = OUTPUT / f"{case.name}-pdfa3.pdf"
            report_path = OUTPUT / f"{case.name}-verapdf.xml"
            pdf_path.write_bytes(pdfa)
            completed = subprocess.run(
                [
                    str(VERAPDF),
                    "--format",
                    "xml",
                    "--flavour",
                    "3b",
                    str(pdf_path),
                ],
                capture_output=True,
                check=False,
                timeout=120,
            )
            report_path.write_bytes(completed.stdout)
            compliant, profile = _validation_report(completed.stdout)
            reader = PdfReader(BytesIO(pdfa))
            extracted = reader.attachments[f"{case.name}.xml"][0]
            source_hash = hashlib.sha256(case.source_xml).hexdigest()
            extracted_hash = hashlib.sha256(extracted).hexdigest()
            page_count = len(reader.pages)
            rendered_text = "\n".join(
                page.extract_text() or "" for page in reader.pages
            )
            text_content_verified = all(
                expected in rendered_text for expected in case.expected_text
            )
            expected_profile = bool(profile and "PDF/A-3B" in profile.upper())
            page_requirement_met = (
                page_count > 1 if case.requires_multiple_pages else page_count >= 1
            )
            result = {
                "case": case.name,
                "pdfa_profile_requested": "PDF/A-3B",
                "verapdf_profile": profile,
                "verapdf_exit_code": completed.returncode,
                "is_compliant": compliant and completed.returncode == 0,
                "expected_profile_reported": expected_profile,
                "document_type": case.invoice.document_type,
                "presentation_language": case.language,
                "page_count": page_count,
                "page_requirement_met": page_requirement_met,
                "text_content_verified": text_content_verified,
                "pdf_sha256": hashlib.sha256(pdfa).hexdigest(),
                "source_xml_sha256": source_hash,
                "extracted_xml_sha256": extracted_hash,
                "xml_integrity": source_hash == extracted_hash,
                "pdf_path": str(pdf_path.relative_to(ROOT)),
                "verapdf_report_path": str(report_path.relative_to(ROOT)),
            }
            (OUTPUT / f"{case.name}-verapdf.json").write_text(
                json.dumps(result, indent=2),
                encoding="utf-8",
            )
            results.append(result)
            print(json.dumps(result, indent=2))
    finally:
        await renderer.close()

    matrix_path = OUTPUT / "matrix-summary.json"
    matrix_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    failures = [
        str(result["case"])
        for result in results
        if not (
            result["is_compliant"]
            and result["expected_profile_reported"]
            and result["page_requirement_met"]
            and result["text_content_verified"]
            and result["xml_integrity"]
        )
    ]
    print(f"Matrix summary: {matrix_path}")
    if failures:
        raise SystemExit(f"PDF/A-3B matrix failures: {', '.join(failures)}")


if __name__ == "__main__":
    asyncio.run(main())
