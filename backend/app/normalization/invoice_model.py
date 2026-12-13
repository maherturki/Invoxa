from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

DocumentType = Literal[
    "invoice",
    "credit_note",
    "debit_note",
    "correction",
    "cancellation",
    "reversal",
    "proforma",
    "advance",
    "self_billed",
    "other",
    "unknown",
]

CapabilityStatus = Literal[
    "DETECTED",
    "PARSING_SUPPORTED",
    "PARSING_AND_PDF_TESTED",
    "PARTIALLY_SUPPORTED",
    "NOT_SUPPORTED",
    "supported",
    "partially_supported",
    "detected_unsupported",
    "unknown",
]
ValidationLevel = Literal[
    "NOT_VALIDATED",
    "XSD_VALIDATED",
    "SCHEMATRON_VALIDATED",
    "FULL_PROFILE_VALIDATION_COMPLETED",
]
ValidationCapability = Literal[
    "NOT_IMPLEMENTED",
    "XSD_VALIDATION_AVAILABLE",
    "SCHEMATRON_VALIDATION_AVAILABLE",
    "CODE_LIST_VALIDATION_AVAILABLE",
    "PROFILE_VALIDATION_AVAILABLE",
]
ProfileResolutionStatus = Literal[
    "IDENTIFIED_SUPPORTED",
    "IDENTIFIED_NOT_IMPLEMENTED",
    "AMBIGUOUS",
    "UNSUPPORTED_VERSION",
    "GENERIC_SYNTAX",
    "UNKNOWN_PROFILE",
    "UNRECOGNIZED",
]


class ProfileCandidate(BaseModel):
    syntax: str
    format: str | None = None
    country: str | None = None
    specification: str | None = None
    profile: str | None = None
    version: str | None = None
    document_type: str | None = None
    implementation_status: Literal[
        "IDENTIFIED_SUPPORTED",
        "IDENTIFIED_NOT_IMPLEMENTED",
        "UNSUPPORTED_VERSION",
    ]
    evidence: list[str] = Field(default_factory=list)
    reason: str | None = None


class ProfileResolution(BaseModel):
    status: ProfileResolutionStatus = "UNRECOGNIZED"
    syntax: str = "unknown"
    format: str | None = None
    country: str | None = None
    specification: str | None = None
    profile: str | None = None
    version: str | None = None
    document_type: str | None = None
    selected_profile: ProfileCandidate | None = None
    candidates: list[ProfileCandidate] = Field(default_factory=list)
    identifiers: dict[str, str] = Field(default_factory=dict)
    confidence: Literal["high", "medium", "low"] = "low"
    evidence: list[str] = Field(default_factory=list)
    reason: str | None = None


class Party(BaseModel):
    name: str | None = None
    address_lines: list[str] = Field(default_factory=list)
    tax_id: str | None = None
    vat_id: str | None = None
    email: str | None = None
    phone: str | None = None
    country_code: str | None = None
    eori: str | None = None
    gln: str | None = None
    customer_id: str | None = None
    role_code: str | None = None
    source_identifiers: dict[str, str] = Field(default_factory=dict)


class InvoiceLine(BaseModel):
    position: str | None = None
    preceding_document_id: str | None = None
    preceding_document_line_id: str | None = None
    description: str
    quantity: str | None = None
    unit: str | None = None
    unit_price: Decimal | None = None
    net_amount: Decimal | None = None
    tax_rate: Decimal | None = None
    tax_amount: Decimal | None = None
    product_identifiers: list[str] = Field(default_factory=list)
    gross_amount: Decimal | None = None
    discount_amount: Decimal | None = None
    gt_u_codes: list[str] = Field(default_factory=list)
    procedure_codes: list[str] = Field(default_factory=list)


class TaxBreakdown(BaseModel):
    category: str | None = None
    tax_rate: Decimal | None = None
    taxable_amount: Decimal | None = None
    tax_amount: Decimal | None = None


class InvoiceAdjustment(BaseModel):
    kind: Literal["discount", "charge"]
    reason: str | None = None
    amount: Decimal | None = None
    percentage: Decimal | None = None
    tax_rate: Decimal | None = None


class Withholding(BaseModel):
    type_code: str | None = None
    amount: Decimal | None = None
    rate: Decimal | None = None
    payment_reason_code: str | None = None


class DocumentReference(BaseModel):
    identifier: str
    reference_type: Literal[
        "preceding_invoice",
        "correction",
        "order",
        "contract",
        "delivery",
        "other",
    ] = "other"
    issue_date: str | None = None
    document_type_code: str | None = None
    description: str | None = None
    source_path: str | None = None
    source_data: str | None = None
    source_identifiers: dict[str, str] = Field(default_factory=dict)


class DeliveryDetails(BaseModel):
    name: str | None = None
    address_lines: list[str] = Field(default_factory=list)
    country_code: str | None = None
    delivery_date: str | None = None
    source_path: str | None = None
    source_data: str | None = None


class CurrencyAmount(BaseModel):
    amount_type: str
    amount: Decimal
    currency: str
    source_path: str | None = None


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
    method_code: str | None = None
    condition_code: str | None = None
    amount: Decimal | None = None
    due_date: str | None = None
    paid: str | None = None
    paid_date: str | None = None
    bank_name: str | None = None


class UnmappedField(BaseModel):
    label: str
    value: str
    source_path: str
    context: dict[str, str] = Field(default_factory=dict)


class InvoiceModel(BaseModel):
    document_title: str | None = None
    invoice_number: str | None = None
    invoice_type: str | None = None
    document_type: DocumentType = "unknown"
    source_document_type_code: str | None = None
    source_document_type_description: str | None = None
    correction_reason: str | None = None
    correction_type_code: str | None = None
    correction_period: str | None = None
    corrected_invoice_number: str | None = None
    issue_date: str | None = None
    due_date: str | None = None
    currency: str | None = None
    purchase_order: str | None = None
    contract_reference: str | None = None
    seller: Party = Field(default_factory=Party)
    buyer: Party = Field(default_factory=Party)
    third_parties: list[Party] = Field(default_factory=list)
    lines: list[InvoiceLine] = Field(default_factory=list)
    adjustments: list[InvoiceAdjustment] = Field(default_factory=list)
    withholdings: list[Withholding] = Field(default_factory=list)
    taxes: list[TaxBreakdown] = Field(default_factory=list)
    totals: MonetaryTotals = Field(default_factory=MonetaryTotals)
    payment: Payment = Field(default_factory=Payment)
    payments: list[Payment] = Field(default_factory=list)
    delivery: DeliveryDetails | None = None
    notes: list[str] = Field(default_factory=list)
    references: list[str] = Field(default_factory=list)
    document_references: list[DocumentReference] = Field(default_factory=list)
    preceding_invoice_references: list[DocumentReference] = Field(default_factory=list)
    source_currency_amounts: list[CurrencyAmount] = Field(default_factory=list)
    supporting_documents: list[SupportingDocument] = Field(default_factory=list)
    unmapped_fields: list[UnmappedField] = Field(default_factory=list)


ValidationStatus = Literal[
    "valid",
    "valid_with_warnings",
    "partially_validated",
    "validation_unsupported",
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
    pdf_received: bool = Field(
        default=False,
        description="The uploaded payload has a PDF file signature.",
    )
    hybrid_pdf: bool = Field(
        default=False,
        description=(
            "An embedded file was discovered in the PDF name tree or document-level "
            "/AF array. This does not assert that invoice XML was found or parsed."
        ),
    )
    embedded_xml_detected: bool = Field(
        default=False,
        description=(
            "An embedded file was identified as XML by its filename or MIME type. "
            "This does not assert that the payload is well-formed or parsed."
        ),
    )
    embedded_xml_extracted: bool = Field(
        default=False,
        description="A unique embedded XML payload was extracted for processing.",
    )
    embedded_attachment_count: int = 0
    embedded_attachment_names: list[str] = Field(default_factory=list)
    embedded_xml_checksum: str | None = None
    embedded_xml_relationship: str | None = None
    embedded_xml_mime_type: str | None = None
    pdfa3_validator: str | None = None
    pdfa3_profile: str | None = None
    pdfa3_reason: str | None = None
    pdfa3_status: Literal[
        "NOT_RUN",
        "PASSED",
        "FAILED",
        "NOT_APPLICABLE",
        "UNSUPPORTED",
        "EXECUTION_ERROR",
    ] = "NOT_APPLICABLE"
    confidence: Literal["high", "medium", "low"]
    reasons: list[str] = Field(default_factory=list)
    recognized_syntax: bool = Field(
        description=(
            "An extracted XML source matches an invoice syntax recognized by the "
            "detector; this does not assert successful invoice parsing."
        )
    )
    identified_specification: bool = Field(
        description="A supported specification identifier was recognized."
    )
    identified_profile: bool = Field(
        description="A supported profile identifier was recognized."
    )
    successfully_parsed: bool = Field(
        description="A parser successfully produced the normalized invoice."
    )
    capability_status: CapabilityStatus = Field(
        default="NOT_SUPPORTED",
        description="The implementation capability for the detected invoice format.",
    )
    validation_level: ValidationLevel = "NOT_VALIDATED"
    validation_capability: ValidationCapability = "NOT_IMPLEMENTED"
    parser_adapter: str | None = None
    profile_resolution: ProfileResolution = Field(default_factory=ProfileResolution)
