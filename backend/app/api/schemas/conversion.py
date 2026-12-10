from pydantic import BaseModel

from app.normalization.invoice_model import (
    DetectionResult,
    InvoiceModel,
    ValidationFinding,
    ValidationStatus,
)


class ConversionResponse(BaseModel):
    session_id: str
    detection: DetectionResult
    invoice: InvoiceModel
    validation_status: ValidationStatus
    findings: list[ValidationFinding]


class PdfRequest(BaseModel):
    language: str = "en"
