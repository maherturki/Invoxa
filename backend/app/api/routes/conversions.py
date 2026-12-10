import re
from pathlib import PurePath

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response
from lxml import etree
from pydantic import ValidationError

from app.api.schemas.conversion import ConversionResponse, PdfRequest
from app.core.config import settings
from app.detection.detector import detect_invoice, parse_xml_secure
from app.formats.base import InvoiceParser
from app.formats.cii import parse_cii
from app.formats.ebinterface import parse_ebinterface
from app.formats.fatturapa import parse_fatturapa
from app.formats.ubl import parse_ubl
from app.normalization.invoice_model import InvoiceModel, ValidationFinding
from app.rendering.pdf_generator import PdfRenderError, generate_pdf
from app.storage.sessions import SessionStore

router = APIRouter(prefix="/api/conversions", tags=["conversions"])
PARSER_ADAPTERS: dict[str, InvoiceParser] = {
    "ubl": parse_ubl,
    "cii": parse_cii,
    "fatturapa": parse_fatturapa,
    "ebinterface": parse_ebinterface,
}
store = SessionStore(
    root=settings.temp_root or None,
    ttl_seconds=settings.session_ttl_seconds,
)


def no_store_headers() -> dict[str, str]:
    return {
        "Cache-Control": "no-store, no-cache, must-revalidate",
        "Pragma": "no-cache",
    }


@router.post("", response_model=ConversionResponse)
async def create_conversion(file: UploadFile = File(...)):  # noqa: B008
    data = await file.read(settings.max_upload_bytes + 1)
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413, detail="The upload exceeds the 25 MB limit."
        )
    if not data:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    detection, xml_data = detect_invoice(data)
    if not detection.recognized_syntax or detection.parser_adapter is None:
        malformed = any("Malformed XML" in reason for reason in detection.reasons)
        status = "parsing_failed" if malformed else "unsupported_format"
        message = (
            "The XML could not be parsed safely."
            if malformed
            else "The invoice syntax was not recognized or is not a supported implementation."
        )
        finding = ValidationFinding(
            stage="syntax" if malformed else "unsupported",
            severity="error" if malformed else "warning",
            code="PARSE_FAILED" if malformed else "FORMAT_NOT_SUPPORTED",
            message=message,
        )
        session = store.create(
            file.filename or "invoice.bin",
            data,
            InvoiceModel(),
            detection,
            status,
            [finding.model_dump()],
        )
        return ConversionResponse(
            session_id=session.id,
            detection=detection,
            invoice=InvoiceModel(),
            validation_status=status,
            findings=[finding],
        )
    try:
        root = parse_xml_secure(xml_data)
        parser = PARSER_ADAPTERS.get(detection.parser_adapter)
        if parser is None:
            raise ValueError("No parser adapter is registered for the detected syntax.")
        invoice = parser(root)
        detection.successfully_parsed = True
        finding = ValidationFinding(
            stage="unsupported",
            severity="warning",
            code="OFFICIAL_VALIDATION_UNAVAILABLE",
            message=(
                "Parsing succeeded, but no XSD, Schematron, or profile validation "
                "was performed."
            ),
        )
        findings = [finding]
        session = store.create(
            file.filename or "invoice.xml",
            data,
            invoice,
            detection,
            "valid_with_warnings",
            [item.model_dump() for item in findings],
        )
        return ConversionResponse(
            session_id=session.id,
            detection=detection,
            invoice=invoice,
            validation_status="valid_with_warnings",
            findings=findings,
        )
    except (ValueError, etree.XMLSyntaxError, ValidationError):
        detection.successfully_parsed = False
        finding = ValidationFinding(
            stage="syntax",
            severity="error",
            code="PARSE_FAILED",
            message="The invoice could not be parsed safely.",
        )
        findings = [finding]
        session = store.create(
            file.filename or "invoice.bin",
            data,
            InvoiceModel(),
            detection,
            "parsing_failed",
            [item.model_dump() for item in findings],
        )
        return ConversionResponse(
            session_id=session.id,
            detection=detection,
            invoice=InvoiceModel(),
            validation_status="parsing_failed",
            findings=findings,
        )


@router.get("/{session_id}")
async def get_conversion(session_id: str):
    session = store.get(session_id)
    if not session:
        raise HTTPException(
            status_code=404, detail="Conversion session not found or expired."
        )
    return Response(
        content=ConversionResponse(
            session_id=session.id,
            detection=session.detection,
            invoice=session.invoice,
            validation_status=session.validation_status,
            findings=session.findings,
        ).model_dump_json(),
        media_type="application/json",
        headers=no_store_headers(),
    )


@router.post("/{session_id}/pdf")
async def generate_conversion_pdf(session_id: str, request: PdfRequest):
    session = store.get(session_id)
    if not session:
        raise HTTPException(
            status_code=404, detail="Conversion session not found or expired."
        )
    if request.language not in {"en", "fr", "de", "it", "nl"}:
        raise HTTPException(
            status_code=422, detail="Unsupported PDF presentation language."
        )
    try:
        pdf = await generate_pdf(session.invoice, request.language)
    except PdfRenderError as exc:
        status_code = 504 if exc.timed_out else 503
        raise HTTPException(
            status_code=status_code,
            detail=(
                "PDF rendering timed out."
                if exc.timed_out
                else "PDF rendering is temporarily unavailable."
            ),
        ) from exc
    base_name = PurePath(session.filename).name.rsplit(".", 1)[0] or "invoice"
    safe_base_name = re.sub(r"[^A-Za-z0-9._-]", "_", base_name)[:80] or "invoice"
    download_name = f"{safe_base_name}-{request.language}.pdf"
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            **no_store_headers(),
            "Content-Disposition": f'attachment; filename="{download_name}"',
            "X-Invoxa-Session": session.id,
        },
    )


@router.delete("/{session_id}", status_code=204)
async def delete_conversion(session_id: str):
    if not store.delete(session_id):
        raise HTTPException(status_code=404, detail="Conversion session not found.")
    return Response(status_code=204, headers=no_store_headers())
