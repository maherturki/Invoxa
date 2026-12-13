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
    pdf_received: true,
    hybrid_pdf: true,
    embedded_xml_detected: true,
    embedded_xml_extracted: true,
    embedded_attachment_count: 1,
    embedded_attachment_names: ["factur-x.xml"],
    embedded_xml_checksum: null,
    embedded_xml_relationship: "/Alternative",
    embedded_xml_mime_type: "application/xml",
    pdfa3_validator: null,
    pdfa3_profile: null,
    pdfa3_reason: "Independent PDF/A-3 verification is unavailable",
    pdfa3_status: "UNSUPPORTED",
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
    profile_resolution: {
      status: "UNRECOGNIZED",
      syntax: "unknown",
      selected_profile: null,
      candidates: [],
      identifiers: {},
      confidence: "low",
      evidence: [],
      reason: "No supported invoice syntax was identified.",
    },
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
];

function rawValidationResult(
  hybridConsistencyStatus: string,
  overallStatus = "PARTIALLY_VALIDATED",
) {
  return {
    overall_status: overallStatus,
    ...Object.fromEntries(
      validationStageFields.map((field) => [field, "NOT_RUN"]),
    ),
    hybrid_consistency_status: hybridConsistencyStatus,
    validation_engine: "SaxonCHE 13.1.1",
    executed_artifacts: {},
    artifact_states: {},
    artifact_block_reasons: {},
    artifact_checksums: {},
    artifact_versions: {},
    validation_timestamp: "2026-03-01T00:00:00Z",
    errors: [],
    warnings: [],
    informational: [],
  };
}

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
    expect(result.detection.pdfReceived).toBe(true);
    expect(result.detection.hybridPdf).toBe(true);
    expect(result.detection.embeddedXmlDetected).toBe(true);
    expect(result.detection.embeddedXmlExtracted).toBe(true);
    expect(result.detection.pdfa3Status).toBe("UNSUPPORTED");
    expect(result.detection.successfullyParsed).toBe(false);
    expect(result.detection.processing).toBe("failed");
  });

  it("preserves partial outcome and hybrid stage status from the API", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          ...unsupportedResponse,
          detection: {
            ...unsupportedResponse.detection,
            recognized_syntax: true,
            successfully_parsed: true,
            parser_adapter: "cii",
          },
          validation_status: "partially_validated",
          validation: rawValidationResult("UNSUPPORTED"),
        }),
      }),
    );

    const result = await requestConversion(
      new File(["invoice"], "invoice.xml", { type: "application/xml" }),
    );

    expect(result.validationStatus).toBe("partially_validated");
    expect(result.validation?.overallStatus).toBe("PARTIALLY_VALIDATED");
    expect(result.validation?.hybridConsistencyStatus).toBe("UNSUPPORTED");
    expect(result.detection.processing).toBe("warning");
  });

  it("accepts a parsed response when profile validation is unsupported", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          ...unsupportedResponse,
          detection: {
            ...unsupportedResponse.detection,
            recognized_syntax: true,
            successfully_parsed: true,
            parser_adapter: "cii",
          },
          validation_status: "validation_unsupported",
          validation: rawValidationResult("UNSUPPORTED", "UNSUPPORTED"),
        }),
      }),
    );

    const result = await requestConversion(
      new File(["invoice"], "invoice.xml", { type: "application/xml" }),
    );

    expect(result.validationStatus).toBe("validation_unsupported");
    expect(result.validation?.overallStatus).toBe("UNSUPPORTED");
    expect(result.detection.processing).toBe("warning");
  });

  it("normalizes ambiguous profile candidates without choosing one", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          ...unsupportedResponse,
          detection: {
            ...unsupportedResponse.detection,
            syntax: "UBL",
            recognized_syntax: true,
            profile_resolution: {
              status: "AMBIGUOUS",
              syntax: "UBL",
              format: "UBL XML",
              document_type: "Invoice",
              selected_profile: null,
              candidates: [
                {
                  syntax: "UBL",
                  format: "Peppol BIS Billing",
                  specification: "Peppol BIS Billing",
                  implementation_status: "IDENTIFIED_NOT_IMPLEMENTED",
                  evidence: ["profile_id=peppol"],
                  reason: "Required identifiers are incomplete.",
                },
                {
                  syntax: "UBL",
                  format: "UBL XML",
                  implementation_status: "IDENTIFIED_SUPPORTED",
                  evidence: ["UBL root recognized"],
                },
              ],
              identifiers: { profile_id: "peppol" },
              confidence: "medium",
              evidence: ["profile_id=peppol"],
              reason: "Profile identifiers conflict.",
            },
          },
        }),
      }),
    );

    const result = await requestConversion(
      new File(["invoice"], "invoice.xml", { type: "application/xml" }),
    );

    expect(result.detection.profileResolution.status).toBe("AMBIGUOUS");
    expect(result.detection.profileResolution.selectedProfile).toBeUndefined();
    expect(result.detection.profileResolution.candidates).toHaveLength(2);
    expect(result.detection.profileResolution.identifiers.profile_id).toBe(
      "peppol",
    );
  });

  it("preserves normalized document and source metadata", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          ...unsupportedResponse,
          detection: {
            ...unsupportedResponse.detection,
            syntax: "KSeF FA(3)",
            recognized_syntax: true,
            successfully_parsed: true,
            capability_status: "PARSING_SUPPORTED",
            parser_adapter: "ksef",
          },
          invoice: {
            ...unsupportedResponse.invoice,
            invoice_number: "KOR-1",
            invoice_type: "KOR",
            document_type: "correction",
            source_document_type_code: "KOR",
            correction_reason: "Corrected amount",
            preceding_invoice_references: [
              {
                identifier: "INV-1",
                reference_type: "correction",
                issue_date: "2026-01-02",
                source_data: "<DaneFaKorygowanej/>",
                source_identifiers: { NrKSeFFaKorygowanej: "KSEF-1" },
              },
            ],
            delivery: {
              name: "Recipient",
              address_lines: ["Street"],
              country_code: "PL",
              source_data: "<Delivery/>",
            },
            source_currency_amounts: [
              {
                amount_type: "PayableAmount",
                amount: "12.3400",
                currency: "EUR",
                source_path: "/Invoice/PayableAmount",
              },
            ],
            unmapped_fields: [
              {
                label: "Extension",
                value: "<Extension/>",
                source_path: "/Invoice/Extension",
                context: { parent: "Invoice", namespace: "urn:test" },
              },
            ],
          },
          validation_status: "valid_with_warnings",
        }),
      }),
    );

    const result = await requestConversion(
      new File(["invoice"], "invoice.xml", { type: "application/xml" }),
    );

    expect(result.invoice.documentType).toBe("correction");
    expect(result.invoice.sourceDocumentTypeCode).toBe("KOR");
    expect(result.invoice.correctionReason).toBe("Corrected amount");
    expect(result.invoice.precedingInvoiceReferences?.[0]).toMatchObject({
      identifier: "INV-1",
      referenceType: "correction",
      sourceData: "<DaneFaKorygowanej/>",
      sourceIdentifiers: { NrKSeFFaKorygowanej: "KSEF-1" },
    });
    expect(result.invoice.delivery?.addressLines).toEqual(["Street"]);
    expect(result.invoice.sourceCurrencyAmounts?.[0]).toEqual({
      amountType: "PayableAmount",
      amount: "12.3400",
      currency: "EUR",
      sourcePath: "/Invoice/PayableAmount",
    });
    expect(result.invoice.unmappedFields?.[0].context).toEqual({
      parent: "Invoice",
      namespace: "urn:test",
    });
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
