import type {
  DetectionResult,
  InvoicePreviewData,
  Party,
  Payment,
  ValidationStatus,
  ValidationResult,
  ValidationFinding,
  ProfileResolution,
  ProfileCandidate,
  DocumentType,
  DocumentReference,
  ValidationStageStatus,
} from "@/types/invoice";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export class ConversionRequestError extends Error {
  constructor(
    readonly code: "network" | "invalid_response" | "request_failed",
    message: string = code,
  ) {
    super(message);
    this.name = "ConversionRequestError";
  }
}

export interface ConversionResult {
  sessionId: string;
  detection: DetectionResult;
  invoice: InvoicePreviewData;
  demo: false;
  validationStatus: ValidationStatus;
  findings: Array<{
    stage: string;
    severity: string;
    code: string;
    message: string;
    source_path?: string | null;
  }>;
  validation: ValidationResult | null;
}

export interface PdfResult {
  blob: Blob;
  fileName: string;
  demo: false;
  outputType?: "ordinary-readable-pdf" | "pdfa3-with-embedded-xml";
  pdfa3Verification?: string;
  pdfa3Profile?: string;
  pdfa3Reason?: string;
}

interface RawParty {
  name?: string | null;
  address_lines?: string[];
  tax_id?: string | null;
  vat_id?: string | null;
  email?: string | null;
  phone?: string | null;
  country_code?: string | null;
}

interface RawPayment {
  iban?: string | null;
  bic?: string | null;
  reference?: string | null;
  terms?: string | null;
}

interface RawDetectionResult {
  country: string | null;
  format: string | null;
  specification: string | null;
  profile: string | null;
  version: string | null;
  syntax: string;
  pdf_received: boolean;
  hybrid_pdf: boolean;
  embedded_xml_detected: boolean;
  embedded_xml_extracted: boolean;
  embedded_attachment_count?: number;
  embedded_attachment_names?: string[];
  embedded_xml_checksum?: string | null;
  embedded_xml_relationship?: string | null;
  embedded_xml_mime_type?: string | null;
  pdfa3_validator?: string | null;
  pdfa3_profile?: string | null;
  pdfa3_reason?: string | null;
  pdfa3_status: DetectionResult["pdfa3Status"];
  confidence: "high" | "medium" | "low";
  reasons: string[];
  recognized_syntax: boolean;
  identified_specification: boolean;
  identified_profile: boolean;
  successfully_parsed: boolean;
  capability_status: DetectionResult["capabilityStatus"];
  validation_level: DetectionResult["validationLevel"];
  validation_capability: DetectionResult["validationCapability"];
  parser_adapter: string | null;
  profile_resolution: {
    status: ProfileResolution["status"];
    syntax: string;
    format?: string | null;
    country?: string | null;
    specification?: string | null;
    profile?: string | null;
    version?: string | null;
    document_type?: string | null;
    selected_profile?: RawProfileCandidate | null;
    candidates: RawProfileCandidate[];
    identifiers: Record<string, string>;
    confidence: "high" | "medium" | "low";
    evidence: string[];
    reason?: string | null;
  };
}

interface RawProfileCandidate {
  syntax: string;
  format?: string | null;
  country?: string | null;
  specification?: string | null;
  profile?: string | null;
  version?: string | null;
  document_type?: string | null;
  implementation_status: ProfileCandidate["implementationStatus"];
  evidence: string[];
  reason?: string | null;
}

interface RawInvoice {
  document_title?: string | null;
  invoice_number?: string | null;
  invoice_type?: string | null;
  document_type?: DocumentType;
  source_document_type_code?: string | null;
  source_document_type_description?: string | null;
  correction_reason?: string | null;
  correction_type_code?: string | null;
  correction_period?: string | null;
  corrected_invoice_number?: string | null;
  issue_date?: string | null;
  due_date?: string | null;
  currency?: string | null;
  purchase_order?: string | null;
  contract_reference?: string | null;
  seller?: RawParty;
  buyer?: RawParty;
  lines?: Array<{
    position?: string | null;
    preceding_document_id?: string | null;
    preceding_document_line_id?: string | null;
    description: string;
    quantity?: string | null;
    unit?: string | null;
    unit_price?: string | number | null;
    net_amount?: string | number | null;
    tax_rate?: string | number | null;
    tax_amount?: string | number | null;
    product_identifiers?: string[];
  }>;
  adjustments?: Array<{
    kind: "discount" | "charge";
    reason?: string | null;
    amount?: string | number | null;
    tax_rate?: string | number | null;
  }>;
  taxes?: Array<{
    category?: string | null;
    tax_rate?: string | number | null;
    taxable_amount?: string | number | null;
    tax_amount?: string | number | null;
  }>;
  totals?: {
    net_amount?: string | number | null;
    tax_amount?: string | number | null;
    gross_amount?: string | number | null;
    amount_due?: string | number | null;
  };
  payment?: RawPayment;
  payments?: RawPayment[];
  delivery?: {
    name?: string | null;
    address_lines?: string[];
    country_code?: string | null;
    delivery_date?: string | null;
    source_path?: string | null;
    source_data?: string | null;
  } | null;
  notes?: string[];
  references?: string[];
  document_references?: Array<{
    identifier: string;
    reference_type: DocumentReference["referenceType"];
    issue_date?: string | null;
    document_type_code?: string | null;
    description?: string | null;
    source_path?: string | null;
    source_data?: string | null;
    source_identifiers?: Record<string, string>;
  }>;
  preceding_invoice_references?: RawInvoice["document_references"];
  source_currency_amounts?: Array<{
    amount_type: string;
    amount: string | number;
    currency: string;
    source_path?: string | null;
  }>;
  supporting_documents?: Array<{
    identifier?: string | null;
    description?: string | null;
  }>;
  unmapped_fields?: Array<{
    label: string;
    value: string;
    source_path: string;
    context?: Record<string, string>;
  }>;
}

interface RawValidationFinding {
  rule_id?: string | null;
  severity: "error" | "warning" | "info";
  message: string;
  location?: string | null;
  source_artifact: string;
  source_artifact_version: string;
}

interface RawValidationResult {
  overall_status: ValidationResult["overallStatus"];
  syntax_status: ValidationResult["syntaxStatus"];
  xsd_status: ValidationResult["xsdStatus"];
  en16931_status: ValidationResult["en16931Status"];
  cross_field_status: ValidationResult["crossFieldStatus"];
  monetary_consistency_status: ValidationResult["monetaryConsistencyStatus"];
  hybrid_consistency_status: ValidationResult["hybridConsistencyStatus"];
  peppol_status: ValidationResult["peppolStatus"];
  peppol_profile?: string | null;
  peppol_validation_status: ValidationResult["peppolValidationStatus"];
  peppol_release?: string | null;
  peppol_artifact_version?: string | null;
  peppol_code_list_status: ValidationResult["peppolCodeListStatus"];
  peppol_document_type?: string | null;
  peppol_block_reason?: string | null;
  country_specific_status: ValidationResult["countrySpecificStatus"];
  country_specific_country?: string | null;
  country_specific_scope?: string | null;
  si_ubl_status: ValidationResult["siUblStatus"];
  si_ubl_version?: string | null;
  nlcius_status: ValidationResult["nlciusStatus"];
  nlcius_version?: string | null;
  nlcius_document_type?: string | null;
  g_account_status: ValidationResult["gAccountStatus"];
  xrechnung_status: ValidationResult["xrechnungStatus"];
  xrechnung_xsd_status: ValidationResult["xrechnungXsdStatus"];
  xrechnung_en16931_status: ValidationResult["xrechnungEn16931Status"];
  xrechnung_cius_status: ValidationResult["xrechnungCiusStatus"];
  xrechnung_extension_status: ValidationResult["xrechnungExtensionStatus"];
  xrechnung_cvd_status: ValidationResult["xrechnungCvdStatus"];
  xrechnung_block_reason?: string | null;
  facturx_status: ValidationResult["facturxStatus"];
  facturx_profile?: string | null;
  facturx_validation_status: ValidationResult["facturxValidationStatus"];
  facturx_block_reason?: string | null;
  zugferd_status: ValidationResult["zugferdStatus"];
  pdfa3_status: ValidationResult["pdfa3Status"];
  fatturapa_status: ValidationResult["fatturapaStatus"];
  fatturapa_profile?: string | null;
  fatturapa_business_rule_status: ValidationResult["fatturapaBusinessRuleStatus"];
  fatturapa_code_list_status: ValidationResult["fatturapaCodeListStatus"];
  fatturapa_block_reason?: string | null;
  ebinterface_status: ValidationResult["ebinterfaceStatus"];
  ebinterface_version?: string | null;
  facturae_status: ValidationResult["facturaeStatus"];
  facturae_version?: string | null;
  facturae_validation_status: ValidationResult["facturaeValidationStatus"];
  facturae_xsd_status: ValidationResult["facturaeXsdStatus"];
  facturae_business_rule_status: ValidationResult["facturaeBusinessRuleStatus"];
  facturae_code_list_status: ValidationResult["facturaeCodeListStatus"];
  facturae_signature_status: ValidationResult["facturaeSignatureStatus"];
  facturae_signature_present?: boolean | null;
  facturae_block_reason?: string | null;
  isdoc_status: ValidationResult["isdocStatus"];
  isdoc_version?: string | null;
  isdoc_document_type?: string | null;
  isdoc_signature_status: ValidationResult["isdocSignatureStatus"];
  isdoc_signature_present?: boolean | null;
  isdoc_block_reason?: string | null;
  eslog_status: ValidationResult["eslogStatus"];
  eslog_version?: string | null;
  eslog_xsd_status: ValidationResult["eslogXsdStatus"];
  eslog_business_rule_status: ValidationResult["eslogBusinessRuleStatus"];
  eslog_code_list_status: ValidationResult["eslogCodeListStatus"];
  eslog_signature_status: ValidationResult["eslogSignatureStatus"];
  eslog_block_reason?: string | null;
  rocius_status: ValidationResult["rociusStatus"];
  rocius_version?: string | null;
  rocius_document_type?: string | null;
  rocius_block_reason?: string | null;
  ksef_status: ValidationResult["ksefStatus"];
  ksef_version?: string | null;
  ksef_schema_status: ValidationResult["ksefSchemaStatus"];
  ksef_business_rule_status: ValidationResult["ksefBusinessRuleStatus"];
  ksef_code_list_status: ValidationResult["ksefCodeListStatus"];
  ksef_block_reason?: string | null;
  validation_engine: string;
  manifest_status: ValidationResult["manifestStatus"];
  executed_artifacts: Record<string, string>;
  artifact_states?: Record<string, string>;
  artifact_block_reasons?: Record<string, string>;
  artifact_checksums?: Record<string, string>;
  code_list_status: ValidationResult["codeListStatus"];
  profile_status: ValidationResult["profileStatus"];
  detected_syntax?: string | null;
  detected_profile?: string | null;
  artifact_versions: Record<string, string>;
  validation_timestamp: string;
  errors: RawValidationFinding[];
  warnings: RawValidationFinding[];
  informational: RawValidationFinding[];
}

interface RawConversionResponse {
  session_id: string;
  detection: RawDetectionResult;
  invoice: RawInvoice;
  validation_status: ValidationStatus;
  findings: ConversionResult["findings"];
  validation: RawValidationResult | null;
}

function isValidationStatus(value: unknown): value is ValidationStatus {
  return (
    typeof value === "string" &&
    [
      "valid",
      "valid_with_warnings",
      "partially_validated",
      "validation_unsupported",
      "validation_failed",
      "unsupported_format",
      "parsing_failed",
    ].some((status) => status === value)
  );
}

const validationStageFields = [
  "syntax_status",
  "xsd_status",
  "en16931_status",
  "cross_field_status",
  "monetary_consistency_status",
  "hybrid_consistency_status",
  "peppol_status",
  "peppol_validation_status",
  "peppol_code_list_status",
  "country_specific_status",
  "si_ubl_status",
  "nlcius_status",
  "g_account_status",
  "xrechnung_status",
  "xrechnung_xsd_status",
  "xrechnung_en16931_status",
  "xrechnung_cius_status",
  "xrechnung_extension_status",
  "xrechnung_cvd_status",
  "facturx_status",
  "facturx_validation_status",
  "zugferd_status",
  "pdfa3_status",
  "fatturapa_status",
  "fatturapa_business_rule_status",
  "fatturapa_code_list_status",
  "ebinterface_status",
  "facturae_status",
  "facturae_validation_status",
  "facturae_xsd_status",
  "facturae_business_rule_status",
  "facturae_code_list_status",
  "facturae_signature_status",
  "isdoc_status",
  "isdoc_signature_status",
  "eslog_status",
  "eslog_xsd_status",
  "eslog_business_rule_status",
  "eslog_code_list_status",
  "eslog_signature_status",
  "rocius_status",
  "ksef_status",
  "ksef_schema_status",
  "ksef_business_rule_status",
  "ksef_code_list_status",
  "manifest_status",
  "code_list_status",
  "profile_status",
] as const;

const validationStageStatuses = new Set([
  "NOT_RUN",
  "PASSED",
  "FAILED",
  "NOT_APPLICABLE",
  "UNSUPPORTED",
  "EXECUTION_ERROR",
]);
const validationOverallStatuses = new Set([
  "PASSED",
  "FAILED",
  "PARTIALLY_VALIDATED",
  "UNSUPPORTED",
  "EXECUTION_ERROR",
]);

function isValidationStageStatus(
  value: unknown,
): value is ValidationStageStatus {
  return typeof value === "string" && validationStageStatuses.has(value);
}

function isValidationOverallStatus(
  value: unknown,
): value is ValidationResult["overallStatus"] {
  return typeof value === "string" && validationOverallStatuses.has(value);
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isRecordArray(value: unknown): value is Record<string, unknown>[] {
  return Array.isArray(value) && value.every(isRecord);
}

function isStringRecord(value: unknown): value is Record<string, string> {
  return (
    isRecord(value) && Object.values(value).every((item) => typeof item === "string")
  );
}

function isRawValidationFinding(value: unknown): value is RawValidationFinding {
  return (
    isRecord(value) &&
    (value.rule_id === undefined ||
      value.rule_id === null ||
      typeof value.rule_id === "string") &&
    typeof value.severity === "string" &&
    ["error", "warning", "info"].includes(value.severity) &&
    typeof value.message === "string" &&
    (value.location === undefined ||
      value.location === null ||
      typeof value.location === "string") &&
    typeof value.source_artifact === "string" &&
    typeof value.source_artifact_version === "string"
  );
}

function isRawDetectionResult(value: unknown): value is RawDetectionResult {
  if (!isRecord(value)) return false;
  return (
    (value.country === null || typeof value.country === "string") &&
    (value.format === null || typeof value.format === "string") &&
    (value.specification === null || typeof value.specification === "string") &&
    (value.profile === null || typeof value.profile === "string") &&
    (value.version === null || typeof value.version === "string") &&
    typeof value.syntax === "string" &&
    typeof value.pdf_received === "boolean" &&
    typeof value.hybrid_pdf === "boolean" &&
    typeof value.embedded_xml_detected === "boolean" &&
    typeof value.embedded_xml_extracted === "boolean" &&
    typeof value.pdfa3_status === "string" &&
    [
      "NOT_RUN",
      "PASSED",
      "FAILED",
      "NOT_APPLICABLE",
      "UNSUPPORTED",
      "EXECUTION_ERROR",
    ].includes(value.pdfa3_status) &&
    typeof value.confidence === "string" &&
    ["high", "medium", "low"].includes(value.confidence) &&
    Array.isArray(value.reasons) &&
    value.reasons.every((reason) => typeof reason === "string") &&
    typeof value.recognized_syntax === "boolean" &&
    typeof value.identified_specification === "boolean" &&
    typeof value.identified_profile === "boolean" &&
    typeof value.successfully_parsed === "boolean" &&
    typeof value.capability_status === "string" &&
    [
      "DETECTED",
      "PARSING_SUPPORTED",
      "PARSING_AND_PDF_TESTED",
      "PARTIALLY_SUPPORTED",
      "NOT_SUPPORTED",
    ].includes(value.capability_status) &&
    typeof value.validation_level === "string" &&
    [
      "NOT_VALIDATED",
      "XSD_VALIDATED",
      "SCHEMATRON_VALIDATED",
      "FULL_PROFILE_VALIDATION_COMPLETED",
    ].includes(value.validation_level) &&
    typeof value.validation_capability === "string" &&
    [
      "NOT_IMPLEMENTED",
      "XSD_VALIDATION_AVAILABLE",
      "SCHEMATRON_VALIDATION_AVAILABLE",
      "CODE_LIST_VALIDATION_AVAILABLE",
      "PROFILE_VALIDATION_AVAILABLE",
    ].includes(value.validation_capability) &&
    (value.parser_adapter === null ||
      typeof value.parser_adapter === "string") &&
    isRawProfileResolution(value.profile_resolution)
  );
}

function isRawProfileCandidate(value: unknown): value is RawProfileCandidate {
  return (
    isRecord(value) &&
    typeof value.syntax === "string" &&
    (value.format === undefined ||
      value.format === null ||
      typeof value.format === "string") &&
    (value.country === undefined ||
      value.country === null ||
      typeof value.country === "string") &&
    (value.specification === undefined ||
      value.specification === null ||
      typeof value.specification === "string") &&
    (value.profile === undefined ||
      value.profile === null ||
      typeof value.profile === "string") &&
    (value.version === undefined ||
      value.version === null ||
      typeof value.version === "string") &&
    (value.document_type === undefined ||
      value.document_type === null ||
      typeof value.document_type === "string") &&
    typeof value.implementation_status === "string" &&
    [
      "IDENTIFIED_SUPPORTED",
      "IDENTIFIED_NOT_IMPLEMENTED",
      "UNSUPPORTED_VERSION",
    ].includes(value.implementation_status) &&
    Array.isArray(value.evidence) &&
    value.evidence.every((item) => typeof item === "string") &&
    (value.reason === undefined ||
      value.reason === null ||
      typeof value.reason === "string")
  );
}

function isRawProfileResolution(
  value: unknown,
): value is RawDetectionResult["profile_resolution"] {
  return (
    isRecord(value) &&
    typeof value.status === "string" &&
    typeof value.syntax === "string" &&
    [
      "IDENTIFIED_SUPPORTED",
      "IDENTIFIED_NOT_IMPLEMENTED",
      "AMBIGUOUS",
      "UNSUPPORTED_VERSION",
      "GENERIC_SYNTAX",
      "UNKNOWN_PROFILE",
      "UNRECOGNIZED",
    ].includes(value.status) &&
    (value.selected_profile === null ||
      value.selected_profile === undefined ||
      isRawProfileCandidate(value.selected_profile)) &&
    Array.isArray(value.candidates) &&
    value.candidates.every(isRawProfileCandidate) &&
    isRecord(value.identifiers) &&
    Object.values(value.identifiers).every(
      (item) => typeof item === "string",
    ) &&
    Array.isArray(value.evidence) &&
    value.evidence.every((item) => typeof item === "string") &&
    typeof value.confidence === "string" &&
    ["high", "medium", "low"].includes(value.confidence) &&
    (value.reason === undefined ||
      value.reason === null ||
      typeof value.reason === "string")
  );
}

function normalizeProfileCandidate(
  candidate: RawProfileCandidate,
): ProfileCandidate {
  return {
    syntax: candidate.syntax,
    format: candidate.format || undefined,
    country: candidate.country || undefined,
    specification: candidate.specification || undefined,
    profile: candidate.profile || undefined,
    version: candidate.version || undefined,
    documentType: candidate.document_type || undefined,
    implementationStatus: candidate.implementation_status,
    evidence: candidate.evidence,
    reason: candidate.reason || undefined,
  };
}

function normalizeProfileResolution(
  resolution: RawDetectionResult["profile_resolution"],
): ProfileResolution {
  return {
    status: resolution.status,
    syntax: resolution.syntax,
    format: resolution.format || undefined,
    country: resolution.country || undefined,
    specification: resolution.specification || undefined,
    profile: resolution.profile || undefined,
    version: resolution.version || undefined,
    documentType: resolution.document_type || undefined,
    selectedProfile: resolution.selected_profile
      ? normalizeProfileCandidate(resolution.selected_profile)
      : undefined,
    candidates: resolution.candidates.map(normalizeProfileCandidate),
    identifiers: resolution.identifiers,
    confidence: resolution.confidence,
    evidence: resolution.evidence,
    reason: resolution.reason || undefined,
  };
}

function isRawInvoice(value: unknown): value is RawInvoice {
  if (!isRecord(value)) return false;
  const recordArrayFields = [
    "lines",
    "adjustments",
    "taxes",
    "payments",
    "supporting_documents",
    "unmapped_fields",
  ];
  for (const field of recordArrayFields) {
    if (!isRecordArray(value[field])) return false;
  }
  for (const field of ["notes", "references"]) {
    if (
      !Array.isArray(value[field]) ||
      !value[field].every((item) => typeof item === "string")
    ) {
      return false;
    }
  }
  const lines = value.lines;
  if (
    !isRecordArray(lines) ||
    !lines.every((line) => typeof line.description === "string")
  ) {
    return false;
  }
  return (
    isRecord(value.seller) &&
    isRecord(value.buyer) &&
    isRecord(value.totals) &&
    isRecord(value.payment)
  );
}

function isRawValidationResult(value: unknown): value is RawValidationResult {
  return (
    isRecord(value) &&
    isValidationOverallStatus(value.overall_status) &&
    validationStageFields.every((field) =>
      isValidationStageStatus(value[field]),
    ) &&
    typeof value.validation_engine === "string" &&
    isStringRecord(value.executed_artifacts) &&
    (value.artifact_states === undefined ||
      isStringRecord(value.artifact_states)) &&
    (value.artifact_block_reasons === undefined ||
      isStringRecord(value.artifact_block_reasons)) &&
    (value.artifact_checksums === undefined ||
      isStringRecord(value.artifact_checksums)) &&
    isStringRecord(value.artifact_versions) &&
    typeof value.validation_timestamp === "string" &&
    Array.isArray(value.errors) &&
    value.errors.every(isRawValidationFinding) &&
    Array.isArray(value.warnings) &&
    value.warnings.every(isRawValidationFinding) &&
    Array.isArray(value.informational) &&
    value.informational.every(isRawValidationFinding)
  );
}

function isRawConversionResponse(
  value: unknown,
): value is RawConversionResponse {
  if (!isRecord(value)) return false;
  return (
    typeof value.session_id === "string" &&
    value.session_id.length > 0 &&
    isRawDetectionResult(value.detection) &&
    isRawInvoice(value.invoice) &&
    isValidationStatus(value.validation_status) &&
    isRecordArray(value.findings) &&
    (value.validation === null || isRawValidationResult(value.validation))
  );
}

function stringValue(value?: string | number | null): string | undefined {
  return value === null || value === undefined ? undefined : String(value);
}

function normalizeParty(party?: RawParty): Party {
  return {
    name: party?.name || undefined,
    address: party?.address_lines || undefined,
    taxId: party?.tax_id || undefined,
    vatId: party?.vat_id || undefined,
    email: party?.email || undefined,
    phone: party?.phone || undefined,
    countryCode: party?.country_code || undefined,
  };
}

function normalizePayment(payment: RawPayment): Payment {
  return {
    iban: payment.iban || undefined,
    bic: payment.bic || undefined,
    reference: payment.reference || undefined,
    terms: payment.terms || undefined,
  };
}

function normalizeInvoice(raw: RawInvoice): InvoicePreviewData {
  return {
    documentTitle: raw.document_title || undefined,
    invoiceNumber: raw.invoice_number || undefined,
    invoiceType: raw.invoice_type || undefined,
    documentType: raw.document_type || undefined,
    sourceDocumentTypeCode: raw.source_document_type_code || undefined,
    sourceDocumentTypeDescription:
      raw.source_document_type_description || undefined,
    correctionReason: raw.correction_reason || undefined,
    correctionTypeCode: raw.correction_type_code || undefined,
    correctionPeriod: raw.correction_period || undefined,
    correctedInvoiceNumber: raw.corrected_invoice_number || undefined,
    issueDate: raw.issue_date || undefined,
    dueDate: raw.due_date || undefined,
    currency: raw.currency || undefined,
    purchaseOrder: raw.purchase_order || undefined,
    contractReference: raw.contract_reference || undefined,
    seller: normalizeParty(raw.seller),
    buyer: normalizeParty(raw.buyer),
    lines: (raw.lines || []).map((line) => ({
      position: line.position || undefined,
      precedingDocumentId: line.preceding_document_id || undefined,
      precedingDocumentLineId: line.preceding_document_line_id || undefined,
      description: line.description,
      quantity: line.quantity || undefined,
      unit: line.unit || undefined,
      unitPrice: stringValue(line.unit_price),
      netAmount: stringValue(line.net_amount),
      taxRate: stringValue(line.tax_rate),
      taxAmount: stringValue(line.tax_amount),
      productIdentifiers: line.product_identifiers || [],
    })),
    adjustments: (raw.adjustments || []).map((adjustment) => ({
      kind: adjustment.kind,
      reason: adjustment.reason || undefined,
      amount: stringValue(adjustment.amount),
      taxRate: stringValue(adjustment.tax_rate),
    })),
    taxes: (raw.taxes || []).map((tax) => ({
      category: tax.category || undefined,
      taxRate: stringValue(tax.tax_rate),
      taxableAmount: stringValue(tax.taxable_amount),
      taxAmount: stringValue(tax.tax_amount),
    })),
    totals: {
      netAmount: stringValue(raw.totals?.net_amount),
      taxAmount: stringValue(raw.totals?.tax_amount),
      grossAmount: stringValue(raw.totals?.gross_amount),
      amountDue: stringValue(raw.totals?.amount_due),
    },
    payment: raw.payment ? normalizePayment(raw.payment) : undefined,
    payments: (raw.payments || []).map(normalizePayment),
    delivery: raw.delivery
      ? {
          name: raw.delivery.name || undefined,
          addressLines: raw.delivery.address_lines || [],
          countryCode: raw.delivery.country_code || undefined,
          deliveryDate: raw.delivery.delivery_date || undefined,
          sourcePath: raw.delivery.source_path || undefined,
          sourceData: raw.delivery.source_data || undefined,
        }
      : undefined,
    notes: raw.notes || undefined,
    references: raw.references || undefined,
    documentReferences: (raw.document_references || []).map((reference) => ({
      identifier: reference.identifier,
      referenceType: reference.reference_type,
      issueDate: reference.issue_date || undefined,
      documentTypeCode: reference.document_type_code || undefined,
      description: reference.description || undefined,
      sourcePath: reference.source_path || undefined,
      sourceData: reference.source_data || undefined,
      sourceIdentifiers: reference.source_identifiers || {},
    })),
    precedingInvoiceReferences: (raw.preceding_invoice_references || []).map(
      (reference) => ({
        identifier: reference.identifier,
        referenceType: reference.reference_type,
        issueDate: reference.issue_date || undefined,
        documentTypeCode: reference.document_type_code || undefined,
        description: reference.description || undefined,
        sourcePath: reference.source_path || undefined,
        sourceData: reference.source_data || undefined,
        sourceIdentifiers: reference.source_identifiers || {},
      }),
    ),
    sourceCurrencyAmounts: (raw.source_currency_amounts || []).map(
      (amount) => ({
        amountType: amount.amount_type,
        amount: String(amount.amount),
        currency: amount.currency,
        sourcePath: amount.source_path || undefined,
      }),
    ),
    supportingDocuments: (raw.supporting_documents || []).map((document) => ({
      identifier: document.identifier || undefined,
      description: document.description || undefined,
    })),
    unmappedFields: (raw.unmapped_fields || []).map((field) => ({
      label: field.label,
      value: field.value,
      sourcePath: field.source_path,
      context: field.context || {},
    })),
  };
}

function normalizeFinding(finding: RawValidationFinding): ValidationFinding {
  return {
    ruleId: finding.rule_id || undefined,
    severity: finding.severity,
    message: finding.message,
    location: finding.location || undefined,
    sourceArtifact: finding.source_artifact,
    sourceArtifactVersion: finding.source_artifact_version,
  };
}

function normalizeValidation(
  raw: RawValidationResult | null,
): ValidationResult | null {
  if (!raw) return null;
  return {
    overallStatus: raw.overall_status,
    syntaxStatus: raw.syntax_status,
    xsdStatus: raw.xsd_status,
    en16931Status: raw.en16931_status,
    crossFieldStatus: raw.cross_field_status,
    monetaryConsistencyStatus: raw.monetary_consistency_status,
    hybridConsistencyStatus: raw.hybrid_consistency_status,
    peppolStatus: raw.peppol_status,
    peppolProfile: raw.peppol_profile || undefined,
    peppolValidationStatus: raw.peppol_validation_status,
    peppolRelease: raw.peppol_release || undefined,
    peppolArtifactVersion: raw.peppol_artifact_version || undefined,
    peppolCodeListStatus: raw.peppol_code_list_status,
    peppolDocumentType: raw.peppol_document_type || undefined,
    peppolBlockReason: raw.peppol_block_reason || undefined,
    countrySpecificStatus: raw.country_specific_status,
    countrySpecificCountry: raw.country_specific_country || undefined,
    countrySpecificScope: raw.country_specific_scope || undefined,
    siUblStatus: raw.si_ubl_status,
    siUblVersion: raw.si_ubl_version || undefined,
    nlciusStatus: raw.nlcius_status,
    nlciusVersion: raw.nlcius_version || undefined,
    nlciusDocumentType: raw.nlcius_document_type || undefined,
    gAccountStatus: raw.g_account_status,
    xrechnungStatus: raw.xrechnung_status,
    xrechnungXsdStatus: raw.xrechnung_xsd_status,
    xrechnungEn16931Status: raw.xrechnung_en16931_status,
    xrechnungCiusStatus: raw.xrechnung_cius_status,
    xrechnungExtensionStatus: raw.xrechnung_extension_status,
    xrechnungCvdStatus: raw.xrechnung_cvd_status,
    xrechnungBlockReason: raw.xrechnung_block_reason || undefined,
    facturxStatus: raw.facturx_status,
    facturxProfile: raw.facturx_profile || undefined,
    facturxValidationStatus: raw.facturx_validation_status,
    facturxBlockReason: raw.facturx_block_reason || undefined,
    zugferdStatus: raw.zugferd_status,
    pdfa3Status: raw.pdfa3_status,
    fatturapaStatus: raw.fatturapa_status,
    fatturapaProfile: raw.fatturapa_profile || undefined,
    fatturapaBusinessRuleStatus: raw.fatturapa_business_rule_status,
    fatturapaCodeListStatus: raw.fatturapa_code_list_status,
    fatturapaBlockReason: raw.fatturapa_block_reason || undefined,
    ebinterfaceStatus: raw.ebinterface_status,
    ebinterfaceVersion: raw.ebinterface_version || undefined,
    facturaeStatus: raw.facturae_status,
    facturaeVersion: raw.facturae_version || undefined,
    facturaeValidationStatus: raw.facturae_validation_status,
    facturaeXsdStatus: raw.facturae_xsd_status,
    facturaeBusinessRuleStatus: raw.facturae_business_rule_status,
    facturaeCodeListStatus: raw.facturae_code_list_status,
    facturaeSignatureStatus: raw.facturae_signature_status,
    facturaeSignaturePresent: raw.facturae_signature_present ?? undefined,
    facturaeBlockReason: raw.facturae_block_reason || undefined,
    isdocStatus: raw.isdoc_status,
    isdocVersion: raw.isdoc_version || undefined,
    isdocDocumentType: raw.isdoc_document_type || undefined,
    isdocSignatureStatus: raw.isdoc_signature_status,
    isdocSignaturePresent: raw.isdoc_signature_present ?? undefined,
    isdocBlockReason: raw.isdoc_block_reason || undefined,
    eslogStatus: raw.eslog_status,
    eslogVersion: raw.eslog_version || undefined,
    eslogXsdStatus: raw.eslog_xsd_status,
    eslogBusinessRuleStatus: raw.eslog_business_rule_status,
    eslogCodeListStatus: raw.eslog_code_list_status,
    eslogSignatureStatus: raw.eslog_signature_status,
    eslogBlockReason: raw.eslog_block_reason || undefined,
    rociusStatus: raw.rocius_status,
    rociusVersion: raw.rocius_version || undefined,
    rociusDocumentType: raw.rocius_document_type || undefined,
    rociusBlockReason: raw.rocius_block_reason || undefined,
    ksefStatus: raw.ksef_status,
    ksefVersion: raw.ksef_version || undefined,
    ksefSchemaStatus: raw.ksef_schema_status,
    ksefBusinessRuleStatus: raw.ksef_business_rule_status,
    ksefCodeListStatus: raw.ksef_code_list_status,
    ksefBlockReason: raw.ksef_block_reason || undefined,
    validationEngine: raw.validation_engine,
    manifestStatus: raw.manifest_status,
    executedArtifacts: raw.executed_artifacts || {},
    artifactStates: raw.artifact_states || {},
    artifactBlockReasons: raw.artifact_block_reasons || {},
    artifactChecksums: raw.artifact_checksums || {},
    codeListStatus: raw.code_list_status,
    profileStatus: raw.profile_status,
    detectedSyntax: raw.detected_syntax || undefined,
    detectedProfile: raw.detected_profile || undefined,
    artifactVersions: raw.artifact_versions,
    validationTimestamp: raw.validation_timestamp,
    errors: raw.errors.map(normalizeFinding),
    warnings: raw.warnings.map(normalizeFinding),
    informational: raw.informational.map(normalizeFinding),
  };
}

async function readError(response: Response): Promise<Error> {
  try {
    const body = (await response.json()) as { detail?: string };
    return new Error(body.detail || "The request could not be completed.");
  } catch {
    return new Error("The request could not be completed.");
  }
}

export async function requestConversion(
  file: File,
  signal?: AbortSignal,
): Promise<ConversionResult> {
  const form = new FormData();
  form.set("file", file);
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/api/conversions`, {
      method: "POST",
      body: form,
      signal,
    });
  } catch (error) {
    if (
      signal?.aborted ||
      (error instanceof Error && error.name === "AbortError")
    ) {
      throw error;
    }
    throw new ConversionRequestError("network");
  }
  if (!response.ok) {
    const error = await readError(response);
    throw new ConversionRequestError("request_failed", error.message);
  }

  let responseBody: unknown;
  try {
    responseBody = await response.json();
  } catch (error) {
    if (
      signal?.aborted ||
      (error instanceof Error && error.name === "AbortError")
    ) {
      throw error;
    }
    if (error instanceof SyntaxError) {
      throw new ConversionRequestError("invalid_response");
    }
    throw new ConversionRequestError("network");
  }
  if (!isRawConversionResponse(responseBody)) {
    throw new ConversionRequestError("invalid_response");
  }
  const raw = responseBody;
  const detection: DetectionResult = {
    country: raw.detection.country,
    format: raw.detection.format,
    specification: raw.detection.specification,
    profile: raw.detection.profile,
    version: raw.detection.version,
    syntax: raw.detection.syntax,
    pdfReceived: raw.detection.pdf_received,
    hybridPdf: raw.detection.hybrid_pdf,
    embeddedXmlDetected: raw.detection.embedded_xml_detected,
    embeddedXmlExtracted: raw.detection.embedded_xml_extracted,
    embeddedAttachmentCount: raw.detection.embedded_attachment_count ?? 0,
    embeddedAttachmentNames: raw.detection.embedded_attachment_names ?? [],
    embeddedXmlChecksum: raw.detection.embedded_xml_checksum ?? null,
    embeddedXmlRelationship: raw.detection.embedded_xml_relationship ?? null,
    embeddedXmlMimeType: raw.detection.embedded_xml_mime_type ?? null,
    pdfa3Validator: raw.detection.pdfa3_validator ?? null,
    pdfa3Profile: raw.detection.pdfa3_profile ?? null,
    pdfa3Reason: raw.detection.pdfa3_reason ?? null,
    pdfa3Status: raw.detection.pdfa3_status,
    confidence: raw.detection.confidence,
    reasons: raw.detection.reasons,
    recognizedSyntax: raw.detection.recognized_syntax,
    identifiedSpecification: raw.detection.identified_specification,
    identifiedProfile: raw.detection.identified_profile,
    successfullyParsed: raw.detection.successfully_parsed,
    capabilityStatus: raw.detection.capability_status,
    validationLevel: raw.detection.validation_level,
    validationCapability: raw.detection.validation_capability,
    parserAdapter: raw.detection.parser_adapter,
    profileResolution: normalizeProfileResolution(
      raw.detection.profile_resolution,
    ),
    processing: !raw.detection.successfully_parsed ||
      raw.validation_status === "validation_failed"
      ? "failed"
      : raw.validation_status === "valid"
        ? "success"
        : "warning",
    validation: raw.validation_status,
    warnings: raw.findings
      .filter((finding) => finding.severity === "warning")
      .map((finding) => finding.message),
  };
  return {
    sessionId: raw.session_id,
    detection,
    invoice: normalizeInvoice(raw.invoice),
    demo: false,
    validationStatus: raw.validation_status,
    findings: raw.findings,
    validation: normalizeValidation(raw.validation),
  };
}

export async function generatePdf(
  sessionId: string,
  language: string,
  outputFormat: "ordinary" | "pdfa3" = "ordinary",
): Promise<PdfResult> {
  const response = await fetch(
    `${API_BASE_URL}/api/conversions/${encodeURIComponent(sessionId)}/pdf`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ language, output_format: outputFormat }),
    },
  );
  if (!response.ok) throw await readError(response);
  const disposition = response.headers.get("Content-Disposition") || "";
  const match = disposition.match(/filename="([^"]+)"/);
  const fileName = match?.[1] || `invoice-${language}.pdf`;
  return {
    blob: await response.blob(),
    fileName,
    demo: false,
    outputType:
      response.headers.get("X-Invoxa-PDF-Type") === "pdfa3-with-embedded-xml"
        ? "pdfa3-with-embedded-xml"
        : "ordinary-readable-pdf",
    pdfa3Verification:
      response.headers.get("X-Invoxa-PDFA3-Verification") || "NOT_RUN",
    pdfa3Profile:
      response.headers.get("X-Invoxa-PDFA3-Profile") || undefined,
    pdfa3Reason:
      response.headers.get("X-Invoxa-PDFA3-Reason") || undefined,
  };
}

export async function deleteConversion(sessionId: string): Promise<void> {
  await fetch(
    `${API_BASE_URL}/api/conversions/${encodeURIComponent(sessionId)}`,
    { method: "DELETE" },
  );
}
