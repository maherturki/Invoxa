from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class Party(BaseModel):
    name: str | None = None
    address_lines: list[str] = Field(default_factory=list)
    tax_id: str | None = None
    vat_id: str | None = None
    email: str | None = None


class InvoiceLine(BaseModel):
    position: str | None = None
    description: str
    quantity: str | None = None
    unit: str | None = None
    unit_price: Decimal | None = None
    net_amount: Decimal | None = None
    tax_rate: Decimal | None = None
    tax_amount: Decimal | None = None


class TaxBreakdown(BaseModel):
    category: str | None = None
    tax_rate: Decimal | None = None
    taxable_amount: Decimal | None = None
    tax_amount: Decimal | None = None


class InvoiceAdjustment(BaseModel):
    kind: Literal["discount", "charge"]
    reason: str | None = None
    amount: Decimal | None = None
    tax_rate: Decimal | None = None


class SupportingDocument(BaseModel):
    identifier: str | None = None
    description: str | None = None


class MonetaryTotals(BaseModel):
    net_amount: Decimal | None = None
    tax_amount: Decimal | None = None
    gross_amount: Decimal | None = None
    amount_due: Decimal | None = None


class Payment(BaseModel):
    iban: str | None = None
    bic: str | None = None
    reference: str | None = None
    terms: str | None = None


class UnmappedField(BaseModel):
    label: str
    value: str
    source_path: str


class InvoiceModel(BaseModel):
    document_title: str | None = None
    invoice_number: str | None = None
    invoice_type: str | None = None
    issue_date: str | None = None
    due_date: str | None = None
    currency: str | None = None
    purchase_order: str | None = None
    contract_reference: str | None = None
    seller: Party = Field(default_factory=Party)
    buyer: Party = Field(default_factory=Party)
    lines: list[InvoiceLine] = Field(default_factory=list)
    adjustments: list[InvoiceAdjustment] = Field(default_factory=list)
    taxes: list[TaxBreakdown] = Field(default_factory=list)
    totals: MonetaryTotals = Field(default_factory=MonetaryTotals)
    payment: Payment = Field(default_factory=Payment)
    notes: list[str] = Field(default_factory=list)
    references: list[str] = Field(default_factory=list)
    supporting_documents: list[SupportingDocument] = Field(default_factory=list)
    unmapped_fields: list[UnmappedField] = Field(default_factory=list)


ValidationStatus = Literal[
    "valid",
    "valid_with_warnings",
    "validation_failed",
    "unsupported_format",
    "parsing_failed",
]


class ValidationFinding(BaseModel):
    stage: Literal["syntax", "xsd", "schematron", "business_rules", "unsupported"]
    severity: Literal["error", "warning", "info"]
    code: str
    message: str
    source_path: str | None = None


class DetectionResult(BaseModel):
    country: str | None = None
    format: str | None = None
    specification: str | None = None
    profile: str | None = None
    version: str | None = None
    syntax: str
    hybrid_pdf: bool = False
    embedded_xml_detected: bool = False
    confidence: Literal["high", "medium", "low"]
    reasons: list[str] = Field(default_factory=list)
    recognized_syntax: bool
    identified_specification: bool
    identified_profile: bool
    successfully_parsed: bool
