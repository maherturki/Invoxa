import json
import re
from datetime import datetime, timezone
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
from app.formats.eslog import parse_eslog
from app.formats.facturae import parse_facturae
from app.formats.fatturapa import parse_fatturapa
from app.formats.isdoc import parse_isdoc
from app.formats.ksef import parse_ksef
from app.formats.ubl import parse_ubl
from app.normalization.invoice_model import InvoiceModel, ValidationFinding
from app.pdfa3 import PdfA3GenerationError, generate_pdfa3, verify_pdfa3
from app.rendering.pdf_generator import PdfRenderError, generate_pdf
from app.storage.sessions import SessionStore
from app.validation.service import validate_invoice

router = APIRouter(prefix="/api/conversions", tags=["conversions"])
PARSER_ADAPTERS: dict[str, InvoiceParser] = {
    "ubl": parse_ubl,
    "cii": parse_cii,
    "fatturapa": parse_fatturapa,
    "facturae": parse_facturae,
    "ksef": parse_ksef,
    "eslog": parse_eslog,
    "isdoc": parse_isdoc,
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
    filename = file.filename or "invoice.bin"
    suffix = PurePath(filename).suffix.lower()
    if suffix not in {".xml", ".pdf"}:
        raise HTTPException(
            status_code=415,
            detail="Only XML and PDF invoice files are supported.",
        )
    data = await file.read(settings.max_upload_bytes + 1)
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413, detail="The upload exceeds the 25 MB limit."
        )
    if not data:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    is_pdf = data.startswith(b"%PDF")
    if suffix == ".pdf" and not is_pdf:
        raise HTTPException(
            status_code=415,
            detail="The PDF file type does not match the document content.",
        )
    if suffix == ".xml" and is_pdf:
        raise HTTPException(
            status_code=415,
            detail="The XML file type does not match the document content.",
        )
    detection, xml_data = detect_invoice(data)
    if not detection.recognized_syntax or detection.parser_adapter is None:
        malformed = any(
            reason.startswith(
                (
                    "Malformed XML:",
                    "Malformed PDF document.",
                    "Malformed embedded XML attachment.",
                )
            )
            for reason in detection.reasons
        )
        status = "parsing_failed" if malformed else "unsupported_format"
        message = (
            "The document could not be parsed safely."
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
            validation=None,
        )
    try:
        root = parse_xml_secure(xml_data)
        parser = PARSER_ADAPTERS.get(detection.parser_adapter)
        if parser is None:
            raise ValueError("No parser adapter is registered for the detected syntax.")
        invoice = parser(root)
        detection.successfully_parsed = True
        validation = validate_invoice(xml_data, detection)
        if detection.syntax in {"UBL", "UN/CEFACT CII"}:
            detection.validation_capability = "SCHEMATRON_VALIDATION_AVAILABLE"
        if validation.xsd_status == "PASSED":
            detection.validation_level = "XSD_VALIDATED"
        elif validation.en16931_status in {"PASSED", "FAILED"}:
            detection.validation_level = "SCHEMATRON_VALIDATED"

        if validation.overall_status == "FAILED":
            outcome_status = "validation_failed"
        elif validation.overall_status in {"UNSUPPORTED", "EXECUTION_ERROR"}:
            outcome_status = "validation_unsupported"
        else:
            outcome_status = "valid_with_warnings"
        findings = [
            ValidationFinding(
                stage="unsupported",
                severity="info",
                code="VALIDATION_EXECUTED",
                message="Official validation stages were executed as described in the result.",
            )
        ]
        session = store.create(
            file.filename or "invoice.xml",
            data,
            invoice,
            detection,
            outcome_status,
            [item.model_dump() for item in findings],
            validation,
            source_xml=xml_data,
        )
        return ConversionResponse(
            session_id=session.id,
            detection=detection,
            invoice=invoice,
            validation_status=outcome_status,
            findings=findings,
            validation=validation,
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
            validation=None,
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
            validation=session.validation,
        ).model_dump_json(),
        media_type="application/json",
        headers=no_store_headers(),
    )


@router.get("/{session_id}/validation")
async def get_conversion_validation(session_id: str):
    session = store.get(session_id)
    if not session:
        raise HTTPException(
            status_code=404, detail="Conversion session not found or expired."
        )
    if session.validation is None:
        return Response(
            content=json.dumps(
                {
                    "overall_status": "UNSUPPORTED",
                    "syntax_status": "NOT_RUN",
                    "xsd_status": "NOT_RUN",
                    "en16931_status": "NOT_RUN",
                    "peppol_status": "NOT_RUN",
                    "peppol_profile": None,
                    "peppol_validation_status": "NOT_RUN",
                    "peppol_release": None,
                    "peppol_artifact_version": None,
                    "peppol_code_list_status": "NOT_RUN",
                    "peppol_document_type": None,
                    "peppol_block_reason": None,
                    "country_specific_status": "NOT_RUN",
                    "country_specific_country": None,
                    "country_specific_scope": None,
                    "xrechnung_status": "NOT_RUN",
                    "xrechnung_xsd_status": "NOT_RUN",
                    "xrechnung_en16931_status": "NOT_RUN",
                    "xrechnung_cius_status": "NOT_RUN",
                    "xrechnung_extension_status": "NOT_RUN",
                    "xrechnung_cvd_status": "NOT_RUN",
                    "xrechnung_block_reason": None,
                    "facturx_status": "NOT_RUN",
                    "facturx_profile": None,
                    "facturx_validation_status": "NOT_RUN",
                    "zugferd_status": "NOT_RUN",
                    "pdfa3_status": "NOT_RUN",
                    "fatturapa_status": "NOT_RUN",
                    "fatturapa_profile": None,
                    "ebinterface_status": "NOT_RUN",
                    "ebinterface_version": None,
                    "validation_engine": "SaxonCHE 13.1.1",
                    "manifest_status": "NOT_RUN",
                    "executed_artifacts": {},
                    "artifact_states": {},
                    "artifact_block_reasons": {},
                    "artifact_checksums": {},
                    "code_list_status": "NOT_RUN",
                    "profile_status": "UNSUPPORTED",
                    "detected_syntax": None,
                    "detected_profile": None,
                    "artifact_versions": {},
                    "validation_timestamp": datetime.now(timezone.utc).isoformat(),
                    "errors": [],
                    "warnings": [],
                    "informational": [],
                }
            ),
            media_type="application/json",
            headers=no_store_headers(),
        )
    return Response(
        content=session.validation.model_dump_json(),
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
        ordinary_pdf = await generate_pdf(session.invoice, request.language)
        if request.output_format == "pdfa3":
            if session.source_xml is None:
                raise HTTPException(
                    status_code=422,
                    detail="PDF/A-3 generation requires an XML invoice source.",
                )
            pdf = generate_pdfa3(
                ordinary_pdf,
                session.source_xml,
                session.source_xml_filename or "invoice.xml",
            )
        else:
            pdf = ordinary_pdf
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=f"PDF/A-3 generation requires a valid XML source: {exc}",
        ) from exc
    except PdfA3GenerationError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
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
    pdf_type = (
        "pdfa3-with-embedded-xml"
        if request.output_format == "pdfa3"
        else "ordinary-readable-pdf"
    )
    verification_status = "NOT_RUN"
    verification_profile = None
    verification_reason = None
    if request.output_format == "pdfa3":
        verification_status, verification_reason, verification_profile = (
            verify_pdfa3(pdf)
        )
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            **no_store_headers(),
            "Content-Disposition": f'attachment; filename="{download_name}"',
            "X-Invoxa-Session": session.id,
            "X-Invoxa-PDF-Type": pdf_type,
            "X-Invoxa-PDFA3-Verification": verification_status,
            **(
                {"X-Invoxa-PDFA3-Profile": verification_profile}
                if verification_profile
                else {}
            ),
            **(
                {"X-Invoxa-PDFA3-Reason": verification_reason[:200]}
                if verification_reason
                else {}
            ),
        },
    )


@router.delete("/{session_id}", status_code=204)
async def delete_conversion(session_id: str):
    if not store.delete(session_id):
        raise HTTPException(status_code=404, detail="Conversion session not found.")
    return Response(status_code=204, headers=no_store_headers())
