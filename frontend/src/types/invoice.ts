export type CapabilityStatus =
  | "DETECTED"
  | "PARSING_SUPPORTED"
  | "PARSING_AND_PDF_TESTED"
  | "PARTIALLY_SUPPORTED"
  | "NOT_SUPPORTED"
  | "supported"
  | "partially_supported"
  | "detected_unsupported"
  | "unknown";

export type ValidationLevel =
  | "NOT_VALIDATED"
  | "XSD_VALIDATED"
  | "SCHEMATRON_VALIDATED"
  | "FULL_PROFILE_VALIDATION_COMPLETED";
export type ValidationCapability =
  | "NOT_IMPLEMENTED"
  | "XSD_VALIDATION_AVAILABLE"
  | "SCHEMATRON_VALIDATION_AVAILABLE"
  | "CODE_LIST_VALIDATION_AVAILABLE"
  | "PROFILE_VALIDATION_AVAILABLE";

export type ProfileResolutionStatus =
  | "IDENTIFIED_SUPPORTED"
  | "IDENTIFIED_NOT_IMPLEMENTED"
  | "AMBIGUOUS"
  | "UNSUPPORTED_VERSION"
  | "GENERIC_SYNTAX"
  | "UNKNOWN_PROFILE"
  | "UNRECOGNIZED";

export interface ProfileCandidate {
  syntax: string;
  format?: string;
  country?: string;
  specification?: string;
  profile?: string;
  version?: string;
  documentType?: string;
  implementationStatus:
    | "IDENTIFIED_SUPPORTED"
    | "IDENTIFIED_NOT_IMPLEMENTED"
    | "UNSUPPORTED_VERSION";
  evidence: string[];
  reason?: string;
}

export interface ProfileResolution {
  status: ProfileResolutionStatus;
  syntax: string;
  format?: string;
  country?: string;
  specification?: string;
  profile?: string;
  version?: string;
  documentType?: string;
  selectedProfile?: ProfileCandidate;
  candidates: ProfileCandidate[];
  identifiers: Record<string, string>;
  confidence: "high" | "medium" | "low";
  evidence: string[];
  reason?: string;
}

export interface Party {
  name?: string;
  address?: string[];
  taxId?: string;
  vatId?: string;
  email?: string;
  phone?: string;
  countryCode?: string;
}

export interface InvoiceLine {
  position?: string;
  precedingDocumentId?: string;
  precedingDocumentLineId?: string;
  description: string;
  quantity?: string;
  unit?: string;
  unitPrice?: string;
  netAmount?: string;
  taxRate?: string;
  taxAmount?: string;
  productIdentifiers?: string[];
}

export interface TaxBreakdown {
  category?: string;
  taxRate?: string;
  taxableAmount?: string;
  taxAmount?: string;
}

export interface Payment {
  iban?: string;
  bic?: string;
  reference?: string;
  terms?: string;
}

export type DocumentType =
  | "invoice"
  | "credit_note"
  | "debit_note"
  | "correction"
  | "cancellation"
  | "reversal"
  | "proforma"
  | "advance"
  | "self_billed"
  | "other"
  | "unknown";

export interface DocumentReference {
  identifier: string;
  referenceType:
    | "preceding_invoice"
    | "correction"
    | "order"
    | "contract"
    | "delivery"
    | "other";
  issueDate?: string;
  documentTypeCode?: string;
  description?: string;
  sourcePath?: string;
  sourceData?: string;
  sourceIdentifiers?: Record<string, string>;
}

export interface InvoicePreviewData {
  documentTitle?: string;
  invoiceNumber?: string;
  invoiceType?: string;
  documentType?: DocumentType;
  sourceDocumentTypeCode?: string;
  sourceDocumentTypeDescription?: string;
  correctionReason?: string;
  correctionTypeCode?: string;
  correctionPeriod?: string;
  correctedInvoiceNumber?: string;
  issueDate?: string;
  dueDate?: string;
  currency?: string;
  purchaseOrder?: string;
  contractReference?: string;
  seller: Party;
  buyer: Party;
  lines: InvoiceLine[];
  adjustments: Array<{
    kind: "discount" | "charge";
    reason?: string;
    amount?: string;
    taxRate?: string;
  }>;
  taxes: TaxBreakdown[];
  totals: {
    netAmount?: string;
    taxAmount?: string;
    grossAmount?: string;
    amountDue?: string;
  };
  payment?: Payment;
  payments: Payment[];
  delivery?: {
    name?: string;
    addressLines: string[];
    countryCode?: string;
    deliveryDate?: string;
    sourcePath?: string;
    sourceData?: string;
  };
  notes?: string[];
  references?: string[];
  documentReferences?: DocumentReference[];
  precedingInvoiceReferences?: DocumentReference[];
  sourceCurrencyAmounts?: Array<{
    amountType: string;
    amount: string;
    currency: string;
    sourcePath?: string;
  }>;
  supportingDocuments?: Array<{
    identifier?: string;
    description?: string;
  }>;
  unmappedFields?: Array<{
    label: string;
    value: string;
    sourcePath: string;
    context: Record<string, string>;
  }>;
}

export type ValidationStatus =
  | "valid"
  | "valid_with_warnings"
  | "partially_validated"
  | "validation_unsupported"
  | "validation_failed"
  | "unsupported_format"
  | "parsing_failed";

export interface DetectionResult {
  country: string | null;
  format: string | null;
  specification: string | null;
  profile: string | null;
  version: string | null;
  syntax: string;
  pdfReceived: boolean;
  /** A file was found in the PDF name tree or document-level /AF array. */
  hybridPdf: boolean;
  /** An embedded file was identified as XML by its name or MIME type. */
  embeddedXmlDetected: boolean;
  embeddedXmlExtracted: boolean;
  embeddedAttachmentCount: number;
  embeddedAttachmentNames: string[];
  embeddedXmlChecksum: string | null;
  embeddedXmlRelationship: string | null;
  embeddedXmlMimeType: string | null;
  pdfa3Validator: string | null;
  pdfa3Profile: string | null;
  pdfa3Reason: string | null;
  pdfa3Status: ValidationStageStatus;
  confidence: "high" | "medium" | "low";
  reasons: string[];
  recognizedSyntax: boolean;
  identifiedSpecification: boolean;
  identifiedProfile: boolean;
  successfullyParsed: boolean;
  capabilityStatus: CapabilityStatus;
  validationLevel: ValidationLevel;
  validationCapability: ValidationCapability;
  parserAdapter: string | null;
  profileResolution: ProfileResolution;
  processing: "success" | "warning" | "failed";
  validation: ValidationStatus;
  warnings: string[];
}

export type ValidationStageStatus =
  | "NOT_RUN"
  | "PASSED"
  | "FAILED"
  | "NOT_APPLICABLE"
  | "UNSUPPORTED"
  | "EXECUTION_ERROR";

export interface ValidationFinding {
  ruleId?: string;
  severity: "error" | "warning" | "info";
  message: string;
  location?: string;
  sourceArtifact: string;
  sourceArtifactVersion: string;
}

export interface ValidationResult {
  overallStatus:
    | "PASSED"
    | "FAILED"
    | "PARTIALLY_VALIDATED"
    | "UNSUPPORTED"
    | "EXECUTION_ERROR";
  syntaxStatus: ValidationStageStatus;
  xsdStatus: ValidationStageStatus;
  en16931Status: ValidationStageStatus;
  crossFieldStatus: ValidationStageStatus;
  monetaryConsistencyStatus: ValidationStageStatus;
  hybridConsistencyStatus: ValidationStageStatus;
  peppolStatus: ValidationStageStatus;
  peppolProfile?: string;
  peppolValidationStatus: ValidationStageStatus;
  peppolRelease?: string;
  peppolArtifactVersion?: string;
  peppolCodeListStatus: ValidationStageStatus;
  peppolDocumentType?: string;
  peppolBlockReason?: string;
  countrySpecificStatus: ValidationStageStatus;
  countrySpecificCountry?: string;
  countrySpecificScope?: string;
  siUblStatus: ValidationStageStatus;
  siUblVersion?: string;
  nlciusStatus: ValidationStageStatus;
  nlciusVersion?: string;
  nlciusDocumentType?: string;
  gAccountStatus: ValidationStageStatus;
  xrechnungStatus: ValidationStageStatus;
  xrechnungXsdStatus: ValidationStageStatus;
  xrechnungEn16931Status: ValidationStageStatus;
  xrechnungCiusStatus: ValidationStageStatus;
  xrechnungExtensionStatus: ValidationStageStatus;
  xrechnungCvdStatus: ValidationStageStatus;
  xrechnungBlockReason?: string;
  facturxStatus: ValidationStageStatus;
  facturxProfile?: string;
  facturxValidationStatus: ValidationStageStatus;
  facturxBlockReason?: string;
  zugferdStatus: ValidationStageStatus;
  pdfa3Status: ValidationStageStatus;
  fatturapaStatus: ValidationStageStatus;
  fatturapaProfile?: string;
  fatturapaBusinessRuleStatus: ValidationStageStatus;
  fatturapaCodeListStatus: ValidationStageStatus;
  fatturapaBlockReason?: string;
  ebinterfaceStatus: ValidationStageStatus;
  ebinterfaceVersion?: string;
  facturaeStatus: ValidationStageStatus;
  facturaeVersion?: string;
  facturaeValidationStatus: ValidationStageStatus;
  facturaeXsdStatus: ValidationStageStatus;
  facturaeBusinessRuleStatus: ValidationStageStatus;
  facturaeCodeListStatus: ValidationStageStatus;
  facturaeSignatureStatus: ValidationStageStatus;
  facturaeSignaturePresent?: boolean;
  facturaeBlockReason?: string;
  isdocStatus: ValidationStageStatus;
  isdocVersion?: string;
  isdocDocumentType?: string;
  isdocSignatureStatus: ValidationStageStatus;
  isdocSignaturePresent?: boolean;
  isdocBlockReason?: string;
  eslogStatus: ValidationStageStatus;
  eslogVersion?: string;
  eslogXsdStatus: ValidationStageStatus;
  eslogBusinessRuleStatus: ValidationStageStatus;
  eslogCodeListStatus: ValidationStageStatus;
  eslogSignatureStatus: ValidationStageStatus;
  eslogBlockReason?: string;
  rociusStatus: ValidationStageStatus;
  rociusVersion?: string;
  rociusDocumentType?: string;
  rociusBlockReason?: string;
  ksefStatus: ValidationStageStatus;
  ksefVersion?: string;
  ksefSchemaStatus: ValidationStageStatus;
  ksefBusinessRuleStatus: ValidationStageStatus;
  ksefCodeListStatus: ValidationStageStatus;
  ksefBlockReason?: string;
  validationEngine: string;
  manifestStatus: ValidationStageStatus;
  executedArtifacts: Record<string, string>;
  artifactStates: Record<string, string>;
  artifactBlockReasons: Record<string, string>;
  artifactChecksums: Record<string, string>;
  codeListStatus: ValidationStageStatus;
  profileStatus: ValidationStageStatus;
  detectedSyntax?: string;
  detectedProfile?: string;
  artifactVersions: Record<string, string>;
  validationTimestamp: string;
  errors: ValidationFinding[];
  warnings: ValidationFinding[];
  informational: ValidationFinding[];
}
