from typing import Literal

from pydantic import BaseModel, Field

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
    validation_status: ValidationStatus = Field(
        description=(
            "Conversion outcome: unsupported_format means no supported parser was "
            "run; parsing_failed means the document could not be parsed; valid, "
            "valid_with_warnings, partially_validated, validation_unsupported, "
            "and validation_failed describe outcome and check completeness; see "
            "`validation` stage statuses for artifact-governed conformance "
            "results. `valid` is used only when applicable mandatory validation "
            "stages pass."
        )
    )
    findings: list[ValidationFinding]
    validation: ValidationResult | None = None


class PdfRequest(BaseModel):
    language: str = "en"
    output_format: Literal["ordinary", "pdfa3"] = "ordinary"
