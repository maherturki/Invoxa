import type {
  DetectionResult,
  InvoicePreviewData,
  Party,
} from "@/types/invoice";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export interface ConversionResult {
  sessionId: string;
  detection: DetectionResult;
  invoice: InvoicePreviewData;
  demo: false;
  validationStatus: string;
  findings: Array<{
    stage: string;
    severity: string;
    code: string;
    message: string;
  }>;
}

export interface PdfResult {
  blob: Blob;
  fileName: string;
  demo: false;
}

interface RawParty {
  name?: string | null;
  address_lines?: string[];
  tax_id?: string | null;
  vat_id?: string | null;
  email?: string | null;
}

interface RawInvoice {
  document_title?: string | null;
  invoice_number?: string | null;
  issue_date?: string | null;
  due_date?: string | null;
  currency?: string | null;
  purchase_order?: string | null;
  seller?: RawParty;
  buyer?: RawParty;
  lines?: Array<{
    position?: string | null;
    description: string;
    quantity?: string | null;
    unit?: string | null;
    unit_price?: string | number | null;
    net_amount?: string | number | null;
    tax_rate?: string | number | null;
    tax_amount?: string | number | null;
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
  payment?: {
    iban?: string | null;
    bic?: string | null;
    reference?: string | null;
    terms?: string | null;
  };
  notes?: string[];
  unmapped_fields?: Array<{
    label: string;
    value: string;
    source_path: string;
  }>;
}

function normalizeParty(party?: RawParty): Party {
  return {
    name: party?.name || undefined,
    address: party?.address_lines || undefined,
    taxId: party?.tax_id || party?.vat_id || undefined,
    email: party?.email || undefined,
  };
}

function normalizeInvoice(raw: RawInvoice): InvoicePreviewData {
  return {
    documentTitle: raw.document_title || undefined,
    invoiceNumber: raw.invoice_number || undefined,
    issueDate: raw.issue_date || undefined,
    dueDate: raw.due_date || undefined,
    currency: raw.currency || undefined,
    purchaseOrder: raw.purchase_order || undefined,
    seller: normalizeParty(raw.seller),
    buyer: normalizeParty(raw.buyer),
    lines: (raw.lines || []).map((line) => ({
      position: line.position || undefined,
      description: line.description,
      quantity: line.quantity || undefined,
      unit: line.unit || undefined,
      unitPrice:
        line.unit_price === null || line.unit_price === undefined
          ? undefined
          : String(line.unit_price),
      netAmount:
        line.net_amount === null || line.net_amount === undefined
          ? undefined
          : String(line.net_amount),
      taxRate:
        line.tax_rate === null || line.tax_rate === undefined
          ? undefined
          : String(line.tax_rate),
      taxAmount:
        line.tax_amount === null || line.tax_amount === undefined
          ? undefined
          : String(line.tax_amount),
    })),
    taxes: (raw.taxes || []).map((tax) => ({
      category: tax.category || undefined,
      taxRate:
        tax.tax_rate === null || tax.tax_rate === undefined
          ? undefined
          : String(tax.tax_rate),
      taxableAmount:
        tax.taxable_amount === null || tax.taxable_amount === undefined
          ? undefined
          : String(tax.taxable_amount),
      taxAmount:
        tax.tax_amount === null || tax.tax_amount === undefined
          ? undefined
          : String(tax.tax_amount),
    })),
    totals: {
      netAmount:
        raw.totals?.net_amount === null || raw.totals?.net_amount === undefined
          ? undefined
          : String(raw.totals.net_amount),
      taxAmount:
        raw.totals?.tax_amount === null || raw.totals?.tax_amount === undefined
          ? undefined
          : String(raw.totals.tax_amount),
      grossAmount:
        raw.totals?.gross_amount === null ||
        raw.totals?.gross_amount === undefined
          ? undefined
          : String(raw.totals.gross_amount),
      amountDue:
        raw.totals?.amount_due === null || raw.totals?.amount_due === undefined
          ? undefined
          : String(raw.totals.amount_due),
    },
    payment: raw.payment
      ? {
          iban: raw.payment.iban || undefined,
          bic: raw.payment.bic || undefined,
          terms: raw.payment.terms || raw.payment.reference || undefined,
        }
      : undefined,
    notes: raw.notes || undefined,
    unmappedFields: (raw.unmapped_fields || []).map((field) => ({
      label: field.label,
      value: field.value,
    })),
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
  const response = await fetch(`${API_BASE_URL}/api/conversions`, {
    method: "POST",
    body: form,
    signal,
  });
  if (!response.ok) throw await readError(response);

  const raw = (await response.json()) as {
    session_id: string;
    detection: DetectionResult;
    invoice: RawInvoice;
    validation_status: string;
    findings: ConversionResult["findings"];
  };
  return {
    sessionId: raw.session_id,
    detection: {
      ...raw.detection,
      format: raw.detection.format,
      processing: raw.detection.successfully_parsed ? "success" : "warning",
      validation: raw.validation_status as DetectionResult["validation"],
      warnings: raw.findings
        .filter((finding) => finding.severity === "warning")
        .map((finding) => finding.message),
    },
    invoice: normalizeInvoice(raw.invoice),
    demo: false,
    validationStatus: raw.validation_status,
    findings: raw.findings,
  };
}

export async function generatePdf(
  sessionId: string,
  language: string,
): Promise<PdfResult> {
  const response = await fetch(
    `${API_BASE_URL}/api/conversions/${encodeURIComponent(sessionId)}/pdf`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ language }),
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
  };
}

export async function deleteConversion(sessionId: string): Promise<void> {
  await fetch(
    `${API_BASE_URL}/api/conversions/${encodeURIComponent(sessionId)}`,
    { method: "DELETE" },
  );
}
