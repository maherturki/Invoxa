import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ConversionWorkspace } from "./ConversionWorkspace";
import {
  ConversionRequestError,
  deleteConversion,
  generatePdf,
  requestConversion,
  type ConversionResult,
} from "@/services/conversion";
import type { ValidationResult } from "@/types/invoice";

vi.mock("next-intl", () => ({
  useTranslations: (namespace: string) => (key: string) =>
    `${namespace}.${key}`,
}));

vi.mock("@/services/conversion", () => ({
  ConversionRequestError: class ConversionRequestError extends Error {
    constructor(
      readonly code: "network" | "invalid_response" | "request_failed",
      message: string = code,
    ) {
      super(message);
    }
  },
  deleteConversion: vi.fn(),
  generatePdf: vi.fn(),
  requestConversion: vi.fn(),
}));

const partialValidation: ValidationResult = {
  overallStatus: "PARTIALLY_VALIDATED",
  syntaxStatus: "PASSED",
  xsdStatus: "UNSUPPORTED",
  en16931Status: "NOT_APPLICABLE",
  crossFieldStatus: "PASSED",
  monetaryConsistencyStatus: "PASSED",
  hybridConsistencyStatus: "UNSUPPORTED",
  peppolStatus: "NOT_APPLICABLE",
  peppolValidationStatus: "NOT_APPLICABLE",
  peppolCodeListStatus: "NOT_APPLICABLE",
  countrySpecificStatus: "NOT_APPLICABLE",
  siUblStatus: "NOT_APPLICABLE",
  nlciusStatus: "NOT_APPLICABLE",
  gAccountStatus: "NOT_APPLICABLE",
  xrechnungStatus: "NOT_APPLICABLE",
  xrechnungXsdStatus: "NOT_APPLICABLE",
  xrechnungEn16931Status: "NOT_APPLICABLE",
  xrechnungCiusStatus: "NOT_APPLICABLE",
  xrechnungExtensionStatus: "NOT_APPLICABLE",
  xrechnungCvdStatus: "NOT_APPLICABLE",
  facturxStatus: "UNSUPPORTED",
  facturxValidationStatus: "UNSUPPORTED",
  zugferdStatus: "UNSUPPORTED",
  pdfa3Status: "UNSUPPORTED",
  fatturapaStatus: "NOT_APPLICABLE",
  fatturapaBusinessRuleStatus: "NOT_APPLICABLE",
  fatturapaCodeListStatus: "NOT_APPLICABLE",
  ebinterfaceStatus: "NOT_APPLICABLE",
  facturaeStatus: "NOT_APPLICABLE",
  facturaeValidationStatus: "NOT_APPLICABLE",
  facturaeXsdStatus: "NOT_APPLICABLE",
  facturaeBusinessRuleStatus: "NOT_APPLICABLE",
  facturaeCodeListStatus: "NOT_APPLICABLE",
  facturaeSignatureStatus: "NOT_APPLICABLE",
  isdocStatus: "NOT_APPLICABLE",
  isdocSignatureStatus: "NOT_APPLICABLE",
  eslogStatus: "NOT_APPLICABLE",
  eslogXsdStatus: "NOT_APPLICABLE",
  eslogBusinessRuleStatus: "NOT_APPLICABLE",
  eslogCodeListStatus: "NOT_APPLICABLE",
  eslogSignatureStatus: "NOT_APPLICABLE",
  rociusStatus: "NOT_APPLICABLE",
  ksefStatus: "NOT_APPLICABLE",
  ksefSchemaStatus: "NOT_APPLICABLE",
  ksefBusinessRuleStatus: "NOT_APPLICABLE",
  ksefCodeListStatus: "NOT_APPLICABLE",
  validationEngine: "SaxonCHE 13.1.1",
  manifestStatus: "PASSED",
  executedArtifacts: {},
  artifactStates: {},
  artifactBlockReasons: {},
  artifactChecksums: {},
  codeListStatus: "NOT_APPLICABLE",
  profileStatus: "UNSUPPORTED",
  artifactVersions: {},
  validationTimestamp: "2026-03-01T00:00:00Z",
  errors: [],
  warnings: [],
  informational: [],
};

const successfulResult: ConversionResult = {
  sessionId: "session-1",
  detection: {
    country: null,
    format: "UBL XML",
    specification: null,
    profile: null,
    version: null,
    syntax: "UBL",
    pdfReceived: false,
    hybridPdf: false,
    embeddedXmlDetected: false,
    embeddedXmlExtracted: false,
    embeddedAttachmentCount: 0,
    embeddedAttachmentNames: [],
    embeddedXmlChecksum: null,
    embeddedXmlRelationship: null,
    embeddedXmlMimeType: null,
    pdfa3Validator: null,
    pdfa3Profile: null,
    pdfa3Reason: null,
    pdfa3Status: "NOT_APPLICABLE",
    confidence: "high",
    reasons: [],
    recognizedSyntax: true,
    identifiedSpecification: false,
    identifiedProfile: false,
    successfullyParsed: true,
    capabilityStatus: "PARSING_SUPPORTED",
    validationLevel: "NOT_VALIDATED",
    validationCapability: "NOT_IMPLEMENTED",
    parserAdapter: "ubl",
    profileResolution: {
      status: "GENERIC_SYNTAX",
      syntax: "UBL",
      format: "UBL XML",
      candidates: [],
      identifiers: {},
      confidence: "high",
      evidence: ["UBL root and namespace recognized"],
      reason:
        "Syntax is recognized, but no national or specification profile was confirmed.",
    },
    processing: "warning",
    validation: "valid_with_warnings",
    warnings: [],
  },
  invoice: {
    invoiceNumber: "INV-1",
    seller: {},
    buyer: {},
    lines: [],
    adjustments: [],
    taxes: [],
    totals: {},
    payments: [],
  },
  demo: false,
  validationStatus: "valid_with_warnings",
  findings: [],
  validation: null,
};

async function submitInvoice() {
  const input = document.querySelector<HTMLInputElement>('input[type="file"]');
  if (!input) throw new Error("Invoice file input was not rendered.");
  fireEvent.change(input, {
    target: {
      files: [
        new File(["<Invoice/>"], "invoice.xml", { type: "application/xml" }),
      ],
    },
  });
  fireEvent.click(screen.getByRole("button", { name: "upload.convert" }));
}

describe("ConversionWorkspace", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
    cleanup();
  });

  it.each([
    ["unsupported_format", "workflow.unsupportedFormat"],
    ["parsing_failed", "workflow.malformedDocument"],
  ] as const)(
    "shows a localized error instead of an empty invoice for %s",
    async (status, message) => {
      vi.mocked(requestConversion).mockResolvedValue({
        ...successfulResult,
        validationStatus: status,
        detection: {
          ...successfulResult.detection,
          successfullyParsed: false,
          capabilityStatus: "NOT_SUPPORTED",
          processing: "failed",
        },
        invoice: {
          ...successfulResult.invoice,
          invoiceNumber: undefined,
        },
      });
      render(<ConversionWorkspace />);

      await submitInvoice();

      expect(await screen.findByRole("alert")).toHaveTextContent(message);
      await new Promise((resolve) => setTimeout(resolve, 250));
      expect(
        screen.queryByText("workflow.indeterminate"),
      ).not.toBeInTheDocument();
      expect(screen.queryByText("invoice.noData")).not.toBeInTheDocument();
      expect(
        screen.queryByRole("button", { name: "workflow.generate" }),
      ).not.toBeInTheDocument();
      expect(deleteConversion).toHaveBeenCalledWith("session-1");
    },
  );

  it("completes a successful conversion and keeps the PDF preview/download flow", async () => {
    vi.mocked(requestConversion).mockResolvedValue(successfulResult);
    vi.mocked(generatePdf).mockResolvedValue({
      blob: new Blob(["%PDF-1.7"]),
      fileName: "invoice-en.pdf",
      demo: false,
    });

    const clickAnchor = vi
      .spyOn(HTMLAnchorElement.prototype, "click")
      .mockImplementation(() => undefined);
    const { container } = render(<ConversionWorkspace />);

    await submitInvoice();

    expect(await screen.findByText("INV-1")).toBeInTheDocument();
    expect(
      screen.getByText("validation.genericSyntaxOnly"),
    ).toBeInTheDocument();
    await new Promise((resolve) => setTimeout(resolve, 250));
    expect(
      screen.queryByText("workflow.indeterminate"),
    ).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "workflow.generate" }));
    await screen.findByRole("button", { name: "workflow.download" });
    const preview = container.querySelector('object[type="application/pdf"]');
    await waitFor(() => {
      expect(preview).toHaveAttribute("data", "blob:test");
    });
    fireEvent.click(screen.getByRole("button", { name: "workflow.download" }));

    expect(clickAnchor).toHaveBeenCalledOnce();
    expect(screen.getByRole("status")).toHaveTextContent(
      "workflow.downloadSuccess",
    );
  });

  it("shows hybrid PDF processing stages without implying PDF/A-3 conformance", async () => {
    vi.mocked(requestConversion).mockResolvedValue({
      ...successfulResult,
      validation: partialValidation,
      detection: {
        ...successfulResult.detection,
        pdfReceived: true,
        hybridPdf: true,
        embeddedXmlDetected: true,
        embeddedXmlExtracted: true,
        identifiedProfile: true,
        successfullyParsed: true,
        pdfa3Status: "UNSUPPORTED",
      },
    });
    render(<ConversionWorkspace />);

    await submitInvoice();

    expect(await screen.findByText("validation.processingStages")).toBeInTheDocument();
    expect(screen.getByText("validation.pdfReceived").parentElement).toHaveTextContent(
      "validation.yes",
    );
    expect(
      screen.getByText("validation.embeddedXmlExtracted").parentElement,
    ).toHaveTextContent("validation.yes");
    expect(
      screen.getByText("validation.profileValidationStatus").parentElement,
    ).toHaveTextContent("UNSUPPORTED");
    const validationSection = screen
      .getByText("validation.validationSection")
      .closest("section");
    if (!validationSection) {
      throw new Error("Validation section was not rendered.");
    }
    expect(
      within(validationSection).getByText("validation.pdfa3").parentElement,
    ).toHaveTextContent("UNSUPPORTED");
    expect(screen.getByText("PARTIALLY_VALIDATED")).toBeInTheDocument();
    expect(
      screen.getByText("validation.hybridConsistency").parentElement,
    ).toHaveTextContent("UNSUPPORTED");
    expect(
      screen.getByText("validation.fatturapaBusinessRules").parentElement,
    ).toHaveTextContent("NOT_APPLICABLE");
    expect(
      screen.getByText("validation.facturaeXsd").parentElement,
    ).toHaveTextContent("NOT_APPLICABLE");
  });

  it("shows ambiguous profile candidates without presenting a selected profile", async () => {
    vi.mocked(requestConversion).mockResolvedValue({
      ...successfulResult,
      detection: {
        ...successfulResult.detection,
        profileResolution: {
          ...successfulResult.detection.profileResolution,
          status: "AMBIGUOUS",
          selectedProfile: undefined,
          candidates: [
            {
              syntax: "UBL",
              format: "Peppol BIS Billing",
              specification: "Peppol BIS Billing",
              implementationStatus: "IDENTIFIED_NOT_IMPLEMENTED",
              evidence: ["profile_id=peppol"],
            },
            {
              syntax: "UBL",
              format: "UBL XML",
              implementationStatus: "IDENTIFIED_SUPPORTED",
              evidence: ["UBL root recognized"],
            },
          ],
        },
      },
    });
    render(<ConversionWorkspace />);

    await submitInvoice();

    expect(
      await screen.findByText("validation.profileAmbiguous"),
    ).toBeInTheDocument();
    expect(screen.getByText(/Peppol BIS Billing/)).toBeInTheDocument();
    expect(
      within(
        screen.getByRole("list", { name: "validation.profileCandidates" }),
      ).getByText("UBL XML"),
    ).toBeInTheDocument();
  });

  it("shows an invalid-response error when no invoice was parsed", async () => {
    vi.mocked(requestConversion).mockResolvedValue({
      ...successfulResult,
      detection: {
        ...successfulResult.detection,
        successfullyParsed: false,
        processing: "failed",
      },
    });
    render(<ConversionWorkspace />);

    await submitInvoice();

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "workflow.invalidResponse",
    );
    await new Promise((resolve) => setTimeout(resolve, 250));
    expect(
      screen.queryByText("workflow.indeterminate"),
    ).not.toBeInTheDocument();
  });

  it.each([
    ["network", "workflow.networkError"],
    ["invalid_response", "workflow.invalidResponse"],
    ["request_failed", "workflow.processingFailed"],
  ] as const)(
    "stops processing and shows the localized %s error",
    async (code, message) => {
      vi.mocked(requestConversion).mockRejectedValue(
        new ConversionRequestError(code),
      );
      render(<ConversionWorkspace />);

      await submitInvoice();

      expect(await screen.findByRole("alert")).toHaveTextContent(message);
      await new Promise((resolve) => setTimeout(resolve, 250));
      expect(
        screen.queryByText("workflow.indeterminate"),
      ).not.toBeInTheDocument();
    },
  );
});
