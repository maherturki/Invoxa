export interface Party {
  name?: string;
  address?: string[];
  taxId?: string;
  email?: string;
}

export interface InvoiceLine {
  position?: string;
  description: string;
  quantity?: string;
  unit?: string;
  unitPrice?: string;
  netAmount?: string;
  taxRate?: string;
  taxAmount?: string;
}

export interface TaxBreakdown {
  category?: string;
  taxRate?: string;
  taxableAmount?: string;
  taxAmount?: string;
}

export interface InvoicePreviewData {
  documentTitle?: string;
  invoiceNumber?: string;
  issueDate?: string;
  dueDate?: string;
  currency?: string;
  purchaseOrder?: string;
  seller: Party;
  buyer: Party;
  lines: InvoiceLine[];
  taxes: TaxBreakdown[];
  totals: {
    netAmount?: string;
    taxAmount?: string;
    grossAmount?: string;
    amountDue?: string;
  };
  payment?: {
    iban?: string;
    bic?: string;
    terms?: string;
  };
  notes?: string[];
  unmappedFields?: Array<{ label: string; value: string }>;
}

export type ValidationStatus =
  | "valid"
  | "valid_with_warnings"
  | "validation_failed"
  | "unsupported_format"
  | "parsing_failed";

export interface DetectionResult {
  country: string | null;
  format: string | null;
  specification?: string | null;
  syntax?: string;
  successfully_parsed?: boolean;
  profile: string | null;
  version: string | null;
  processing: "success" | "warning" | "failed";
  validation: ValidationStatus;
  warnings: string[];
  error?: string;
}
