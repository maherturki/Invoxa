from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

StageStatus = Literal[
    "NOT_RUN",
    "PASSED",
    "FAILED",
    "NOT_APPLICABLE",
    "UNSUPPORTED",
    "EXECUTION_ERROR",
]

OverallStatus = Literal[
    "PASSED",
    "FAILED",
    "PARTIALLY_VALIDATED",
    "UNSUPPORTED",
    "EXECUTION_ERROR",
]


class ValidationFinding(BaseModel):
    rule_id: str | None = None
    severity: Literal["error", "warning", "info"]
    message: str
    location: str | None = None
    source_artifact: str
    source_artifact_version: str


class ValidationResult(BaseModel):
    overall_status: OverallStatus
    syntax_status: StageStatus
    xsd_status: StageStatus
    en16931_status: StageStatus
    cross_field_status: StageStatus = "NOT_RUN"
    monetary_consistency_status: StageStatus = "NOT_RUN"
    hybrid_consistency_status: StageStatus = "NOT_RUN"
    peppol_status: StageStatus = "NOT_RUN"
    peppol_profile: str | None = None
    peppol_validation_status: StageStatus = "NOT_RUN"
    peppol_release: str | None = None
    peppol_artifact_version: str | None = None
    peppol_code_list_status: StageStatus = "NOT_RUN"
    peppol_document_type: str | None = None
    peppol_block_reason: str | None = None
    country_specific_status: StageStatus = "NOT_RUN"
    country_specific_country: str | None = None
    country_specific_scope: str | None = None
    si_ubl_status: StageStatus = "NOT_RUN"
    si_ubl_version: str | None = None
    nlcius_status: StageStatus = "NOT_RUN"
    nlcius_version: str | None = None
    nlcius_document_type: str | None = None
    g_account_status: StageStatus = "NOT_RUN"
    ksef_status: StageStatus = "NOT_RUN"
    ksef_version: str | None = None
    ksef_schema_status: StageStatus = "NOT_RUN"
    ksef_business_rule_status: StageStatus = "NOT_RUN"
    ksef_code_list_status: StageStatus = "NOT_RUN"
    ksef_block_reason: str | None = None
    xrechnung_status: StageStatus = "NOT_RUN"
    xrechnung_xsd_status: StageStatus = "NOT_RUN"
    xrechnung_en16931_status: StageStatus = "NOT_RUN"
    xrechnung_cius_status: StageStatus = "NOT_RUN"
    xrechnung_extension_status: StageStatus = "NOT_RUN"
    xrechnung_cvd_status: StageStatus = "NOT_RUN"
    xrechnung_block_reason: str | None = None
    facturx_status: StageStatus = "NOT_RUN"
    facturx_profile: str | None = None
    facturx_validation_status: StageStatus = "NOT_RUN"
    facturx_block_reason: str | None = None
    zugferd_status: StageStatus = "NOT_RUN"
    pdfa3_status: StageStatus = "NOT_RUN"
    fatturapa_status: StageStatus = "NOT_RUN"
    fatturapa_profile: str | None = None
    fatturapa_xsd_status: StageStatus = "NOT_RUN"
    fatturapa_business_rule_status: StageStatus = "NOT_RUN"
    fatturapa_code_list_status: StageStatus = "NOT_RUN"
    fatturapa_block_reason: str | None = None
    ebinterface_status: StageStatus = "NOT_RUN"
    ebinterface_version: str | None = None
    facturae_status: StageStatus = "NOT_RUN"
    facturae_version: str | None = None
    facturae_validation_status: StageStatus = "NOT_RUN"
    facturae_xsd_status: StageStatus = "NOT_RUN"
    facturae_business_rule_status: StageStatus = "NOT_RUN"
    facturae_code_list_status: StageStatus = "NOT_RUN"
    facturae_signature_status: StageStatus = "NOT_RUN"
    facturae_signature_present: bool | None = None
    facturae_block_reason: str | None = None
    isdoc_status: StageStatus = "NOT_RUN"
    isdoc_version: str | None = None
    isdoc_document_type: str | None = None
    isdoc_schematron_status: StageStatus = "NOT_RUN"
    isdoc_signature_status: StageStatus = "NOT_RUN"
    isdoc_signature_present: bool | None = None
    isdoc_block_reason: str | None = None
    eslog_status: StageStatus = "NOT_RUN"
    eslog_version: str | None = None
    eslog_xsd_status: StageStatus = "NOT_RUN"
    eslog_business_rule_status: StageStatus = "NOT_RUN"
    eslog_code_list_status: StageStatus = "NOT_RUN"
    eslog_signature_status: StageStatus = "NOT_RUN"
    eslog_block_reason: str | None = None
    rocius_status: StageStatus = "NOT_RUN"
    rocius_version: str | None = None
    rocius_document_type: str | None = None
    rocius_block_reason: str | None = None
    code_list_status: StageStatus
    profile_status: StageStatus
    detected_syntax: str | None = None
    detected_profile: str | None = None
    artifact_versions: dict[str, str] = Field(default_factory=dict)
    validation_timestamp: datetime
    errors: list[ValidationFinding] = Field(default_factory=list)
    warnings: list[ValidationFinding] = Field(default_factory=list)
    informational: list[ValidationFinding] = Field(default_factory=list)
    validation_engine: str = "SaxonCHE 13.1.1"
    manifest_status: StageStatus = "NOT_RUN"
    executed_artifacts: dict[str, str] = Field(default_factory=dict)
    artifact_states: dict[str, str] = Field(default_factory=dict)
    artifact_block_reasons: dict[str, str] = Field(default_factory=dict)
    artifact_checksums: dict[str, str] = Field(default_factory=dict)

    @property
    def error_count(self) -> int:
        return len(self.errors)

    @property
    def warning_count(self) -> int:
        return len(self.warnings)
