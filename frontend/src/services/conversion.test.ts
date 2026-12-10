import { afterEach, describe, expect, it, vi } from "vitest";
import { requestConversion } from "@/services/conversion";

const unsupportedResponse = {
  session_id: "session-1",
  detection: {
    country: null,
    format: null,
    specification: null,
    profile: null,
    version: null,
    syntax: "unknown",
    hybrid_pdf: true,
    embedded_xml_detected: true,
    confidence: "low",
    reasons: ["Embedded XML attachment filename is not supported."],
    recognized_syntax: false,
    identified_specification: false,
    identified_profile: false,
    successfully_parsed: false,
    capability_status: "NOT_SUPPORTED",
    validation_level: "NOT_VALIDATED",
    validation_capability: "NOT_IMPLEMENTED",
    parser_adapter: null,
  },
  invoice: {
    seller: {},
    buyer: {},
    lines: [],
    adjustments: [],
    taxes: [],
    totals: {},
    payment: {},
    payments: [],
    notes: [],
    references: [],
    supporting_documents: [],
    unmapped_fields: [],
  },
  validation_status: "unsupported_format",
  findings: [
    {
      stage: "unsupported",
      severity: "warning",
      code: "FORMAT_NOT_SUPPORTED",
      message: "Unsupported invoice format.",
    },
  ],
  validation: null,
};

describe("requestConversion", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("preserves an HTTP 200 unsupported result without treating it as parsed", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => unsupportedResponse,
      }),
    );

    const result = await requestConversion(
      new File(["invoice"], "invoice.pdf", { type: "application/pdf" }),
    );

    expect(result.validationStatus).toBe("unsupported_format");
    expect(result.detection.hybridPdf).toBe(true);
    expect(result.detection.embeddedXmlDetected).toBe(true);
    expect(result.detection.successfullyParsed).toBe(false);
    expect(result.detection.processing).toBe("failed");
  });

  it("rejects malformed or incomplete successful responses", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({}),
      }),
    );

    await expect(
      requestConversion(new File(["invoice"], "invoice.xml")),
    ).rejects.toMatchObject({
      code: "invalid_response",
    });
  });

  it("classifies an unparsable JSON response as invalid", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => {
          throw new SyntaxError("Invalid JSON");
        },
      }),
    );

    await expect(
      requestConversion(new File(["invoice"], "invoice.xml")),
    ).rejects.toMatchObject({
      code: "invalid_response",
    });
  });

  it("classifies a response-body read failure as a network error", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => {
          throw new TypeError("Failed to read response body.");
        },
      }),
    );

    await expect(
      requestConversion(new File(["invoice"], "invoice.xml")),
    ).rejects.toMatchObject({
      code: "network",
    });
  });

  it("does not accept an empty invoice as a successful response", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          ...unsupportedResponse,
          detection: {
            ...unsupportedResponse.detection,
            successfully_parsed: true,
          },
          invoice: {},
          validation_status: "valid",
        }),
      }),
    );

    await expect(
      requestConversion(new File(["invoice"], "invoice.xml")),
    ).rejects.toMatchObject({
      code: "invalid_response",
    });
  });

  it("classifies network failures for localized UI handling", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new TypeError("Failed to fetch")),
    );

    await expect(
      requestConversion(new File(["invoice"], "invoice.xml")),
    ).rejects.toMatchObject({
      code: "network",
    });
  });

  it("classifies non-success HTTP responses as request failures", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        json: async () => ({ detail: "Upload rejected." }),
      }),
    );

    await expect(
      requestConversion(new File(["invoice"], "invoice.xml")),
    ).rejects.toMatchObject({
      code: "request_failed",
      message: "Upload rejected.",
    });
  });
});
