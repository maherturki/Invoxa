from pydantic import BaseModel

from app.normalization.invoice_model import DetectionResult, InvoiceModel


class ConversionResponse(BaseModel):
    session_id: str
    detection: DetectionResult
    invoice: InvoiceModel
    validation_status: str
    findings: list[dict]


class PdfRequest(BaseModel):
    language: str = "en"
