from pydantic import BaseModel

from app.normalization.invoice_model import (
    DetectionResult,
    InvoiceModel,
    ValidationFinding,
    ValidationStatus,
)
from app.validation.models import ValidationResult


class ConversionResponse(BaseModel):
    session_id: str
    detection: DetectionResult
    invoice: InvoiceModel
    validation_status: ValidationStatus
    findings: list[ValidationFinding]
    validation: ValidationResult | None = None


class PdfRequest(BaseModel):
    language: str = "en"
