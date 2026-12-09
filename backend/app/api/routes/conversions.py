from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response

from app.api.schemas.conversion import ConversionResponse, PdfRequest
from app.core.config import settings
from app.detection.detector import detect_invoice, parse_xml_secure
from app.formats.cii import parse_cii
from app.formats.fatturapa import parse_fatturapa
from app.formats.ubl import parse_ubl
from app.normalization.invoice_model import InvoiceModel
from app.rendering.pdf_generator import generate_pdf
from app.storage.sessions import SessionStore

router = APIRouter(prefix="/api/conversions", tags=["conversions"])
store = SessionStore(ttl_seconds=settings.session_ttl_seconds)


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
    if not detection.recognized_syntax:
        malformed = any("Malformed XML" in reason for reason in detection.reasons)
        status = "parsing_failed" if malformed else "unsupported_format"
        message = (
            "The XML could not be parsed safely."
            if malformed
            else "The invoice syntax was not recognized or is not a supported implementation."
        )
        session = store.create(
            file.filename or "invoice.bin", data, InvoiceModel(), detection, status, []
        )
        return ConversionResponse(
            session_id=session.id,
            detection=detection,
            invoice=InvoiceModel(),
            validation_status=status,
            findings=[
                {
                    "stage": "syntax" if malformed else "unsupported",
                    "severity": "error" if malformed else "warning",
                    "code": "PARSE_FAILED" if malformed else "FORMAT_NOT_SUPPORTED",
                    "message": message,
                }
            ],
        )
    try:
        root = parse_xml_secure(xml_data)
        if detection.syntax == "UBL 2.1":
            invoice = parse_ubl(root)
        elif detection.syntax == "UN/CEFACT CII":
            invoice = parse_cii(root)
        elif detection.syntax == "FatturaPA":
            invoice = parse_fatturapa(root)
        else:
            raise ValueError("Unsupported parsed syntax")
        detection.successfully_parsed = True
        findings = [
            {
                "stage": "unsupported",
                "severity": "warning",
                "code": "OFFICIAL_VALIDATION_UNAVAILABLE",
                "message": "Official XSD/Schematron validation artifacts are not installed for this profile.",
            }
        ]
        session = store.create(
            file.filename or "invoice.xml",
            data,
            invoice,
            detection,
            "valid_with_warnings",
            findings,
        )
        return ConversionResponse(
            session_id=session.id,
            detection=detection,
            invoice=invoice,
            validation_status="valid_with_warnings",
            findings=findings,
        )
    except Exception:
        findings = [
            {
                "stage": "syntax",
                "severity": "error",
                "code": "PARSE_FAILED",
                "message": "The invoice could not be parsed safely.",
            }
        ]
        session = store.create(
            file.filename or "invoice.bin",
            data,
            InvoiceModel(),
            detection,
            "parsing_failed",
            findings,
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
    language = (
        request.language if request.language in {"en", "fr", "de", "it", "nl"} else "en"
    )
    try:
        pdf = generate_pdf(session.invoice, language)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    session.pdf_data = pdf
    base_name = session.filename.rsplit(".", 1)[0] or "invoice"
    download_name = f"{base_name}-{language}.pdf"
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            **no_store_headers(),
            "Content-Disposition": f'attachment; filename="{download_name.replace(chr(34), "")}"',
            "X-Invoxa-Session": session.id,
        },
    )


@router.delete("/{session_id}", status_code=204)
async def delete_conversion(session_id: str):
    if not store.delete(session_id):
        raise HTTPException(status_code=404, detail="Conversion session not found.")
    return Response(status_code=204, headers=no_store_headers())
