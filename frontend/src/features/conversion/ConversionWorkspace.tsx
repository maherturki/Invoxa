"use client";

import { AlertCircle, CheckCircle2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { useEffect, useRef, useState } from "react";
import { FileUpload } from "@/components/upload/FileUpload";
import { InvoicePreview } from "@/components/invoice/InvoicePreview";
import { PdfViewer } from "@/components/pdf/PdfViewer";
import { Button } from "@/components/ui/Button";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { pdfLanguages, type PdfLanguage } from "@/config/invoxa";
import {
  ConversionRequestError,
  deleteConversion,
  generatePdf as generatePdfForSession,
  requestConversion,
  type PdfResult,
} from "@/services/conversion";
import type { ConversionResult } from "@/services/conversion";

type Stage = "initial" | "uploading" | "processing" | "result" | "pdf";

export function ConversionWorkspace() {
  const t = useTranslations("workflow");
  const validation = useTranslations("validation");
  const pdfT = useTranslations("pdfLanguages");
  const uploadT = useTranslations("upload");
  const [file, setFile] = useState<File | null>(null);
  const [stage, setStage] = useState<Stage>("initial");
  const progress: number | null = null;
  const [result, setResult] = useState<ConversionResult | null>(null);
  const [pdfLanguage, setPdfLanguage] = useState<PdfLanguage>("en");
  const [pdfOutputFormat, setPdfOutputFormat] = useState<
    "ordinary" | "pdfa3"
  >("ordinary");
  const [pdfResult, setPdfResult] = useState<PdfResult | null>(null);
  const [pdfLoading, setPdfLoading] = useState(false);
  const [downloaded, setDownloaded] = useState(false);
  const [error, setError] = useState("");
  const controllerRef = useRef<AbortController | null>(null);
  const processingTimerRef = useRef<number | null>(null);
  const sessionIdRef = useRef<string | null>(null);

  function clearProcessingTimer() {
    if (processingTimerRef.current !== null) {
      window.clearTimeout(processingTimerRef.current);
      processingTimerRef.current = null;
    }
  }

  useEffect(
    () => () => {
      controllerRef.current?.abort();
      clearProcessingTimer();
      if (sessionIdRef.current) {
        void deleteConversion(sessionIdRef.current);
      }
    },
    [],
  );

  async function convert() {
    if (!file) return;
    clearProcessingTimer();
    setError("");
    setResult(null);
    setPdfResult(null);
    setDownloaded(false);
    setStage("uploading");
    const controller = new AbortController();
    controllerRef.current = controller;
    processingTimerRef.current = window.setTimeout(() => {
      processingTimerRef.current = null;
      setStage("processing");
    }, 220);

    try {
      const next = await requestConversion(file, controller.signal);
      if (next.validationStatus === "unsupported_format") {
        void deleteConversion(next.sessionId);
        setError(t("unsupportedFormat"));
        setStage("initial");
        return;
      }
      if (next.validationStatus === "parsing_failed") {
        void deleteConversion(next.sessionId);
        setError(t("malformedDocument"));
        setStage("initial");
        return;
      }
      if (!next.detection.successfullyParsed) {
        void deleteConversion(next.sessionId);
        setError(t("invalidResponse"));
        setStage("initial");
        return;
      }
      sessionIdRef.current = next.sessionId;
      setResult(next);
      setStage("result");
    } catch (caught) {
      if (caught instanceof Error && caught.name === "AbortError") return;
      if (caught instanceof ConversionRequestError) {
        if (caught.code === "network") {
          setError(t("networkError"));
        } else if (caught.code === "invalid_response") {
          setError(t("invalidResponse"));
        } else {
          setError(
            caught.message === caught.code
              ? t("processingFailed")
              : `${t("processingFailed")} ${caught.message}`,
          );
        }
      } else {
        setError(
          caught instanceof Error ? caught.message : t("processingFailed"),
        );
      }
      setStage("initial");
    } finally {
      clearProcessingTimer();
    }
  }

  function cancel() {
    controllerRef.current?.abort();
    clearProcessingTimer();
    setStage("initial");
  }

  function resetConversion() {
    controllerRef.current?.abort();
    clearProcessingTimer();
    if (sessionIdRef.current) {
      void deleteConversion(sessionIdRef.current);
      sessionIdRef.current = null;
    }
    setFile(null);
    setResult(null);
    setPdfResult(null);
    setDownloaded(false);
    setError("");
    setStage("initial");
  }

  async function generatePdf() {
    if (!result || pdfLoading) return;
    setError("");
    setPdfResult(null);
    setDownloaded(false);
    setPdfLoading(true);
    try {
      const next = await generatePdfForSession(
        result.sessionId,
        pdfLanguage,
        pdfOutputFormat,
      );
      setPdfResult(next);
      setStage("pdf");
    } catch (caught) {
      setError(
        caught instanceof Error ? caught.message : t("processingFailed"),
      );
    } finally {
      setPdfLoading(false);
    }
  }

  function downloadPdf(url: string) {
    if (!pdfResult) return;
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = pdfResult.fileName;
    anchor.click();
    setDownloaded(true);
  }

  const capabilityLabel = result?.detection.capabilityStatus
    ? {
        DETECTED: validation("detectedOnly"),
        PARSING_SUPPORTED: validation("parseSupported"),
        PARSING_AND_PDF_TESTED: validation("parseSupported"),
        PARTIALLY_SUPPORTED: validation("partiallySupported"),
        NOT_SUPPORTED: validation("unsupportedCapability"),
        supported: validation("parseSupported"),
        partially_supported: validation("partiallySupported"),
        detected_unsupported: validation("unsupportedCapability"),
        unknown: validation("detectedOnly"),
      }[result.detection.capabilityStatus]
    : "";
  const validationLabel = result
    ? result.detection.validationCapability === "NOT_IMPLEMENTED"
      ? validation("notValidated")
      : result.detection.validationCapability
    : "";
  const profileResolutionLabel = result
    ? validation(
        {
          IDENTIFIED_SUPPORTED: "profileIdentifiedSupported",
          IDENTIFIED_NOT_IMPLEMENTED: "profileIdentifiedNotImplemented",
          AMBIGUOUS: "profileAmbiguous",
          UNSUPPORTED_VERSION: "profileUnsupportedVersion",
          GENERIC_SYNTAX: "genericSyntaxOnly",
          UNKNOWN_PROFILE: "unknownProfile",
          UNRECOGNIZED: "syntaxUnrecognized",
        }[result.detection.profileResolution.status],
      )
    : "";
  const artifactStates = result?.validation?.artifactStates || {};
  const artifactBlockReasons = result?.validation?.artifactBlockReasons || {};
  const executedArtifacts = result?.validation?.executedArtifacts || {};
  const artifactChecksums = result?.validation?.artifactChecksums || {};

  return (
    <section id="upload" className="scroll-mt-24">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[#527D6A]">
            {t("initial")}
          </p>
          <h2 className="mt-2 text-3xl font-semibold tracking-tight text-[#183D35]">
            {t("title")}
          </h2>
        </div>
        <div className="flex flex-wrap gap-2" aria-label="Conversion progress">
          {(["initial", "processing", "preview", "pdf"] as const).map(
            (step, index) => (
              <span
                key={step}
                className={`rounded-full border px-3 py-1 text-xs font-semibold ${(stage === "pdf" && index === 3) || (stage === "result" && index === 2) || (stage === "processing" && index === 1) || (stage === "initial" && index === 0) ? "border-[#183D35] bg-[#183D35] text-white" : "border-[#D8DFDB] bg-white text-[#65736D]"}`}
              >
                {index + 1}. {step === "processing" ? t("processing") : t(step)}
              </span>
            ),
          )}
        </div>
      </div>

      {error && stage !== "pdf" && (
        <div
          role="alert"
          className="mb-4 flex items-start gap-3 rounded-lg border border-[#E6B8B8] bg-[#FFF2F2] px-4 py-3 text-sm text-[#A52A2A]"
        >
          <AlertCircle className="mt-0.5 size-4 shrink-0" />
          {error}
        </div>
      )}

      {stage !== "result" && stage !== "pdf" && (
        <FileUpload
          file={file}
          onFileChange={setFile}
          onConvert={convert}
          onCancel={cancel}
          busy={stage === "uploading" || stage === "processing"}
          progress={progress}
        />
      )}

      {(stage === "uploading" || stage === "processing") && (
        <div className="mt-4 flex items-center gap-3 rounded-lg border border-[#D8DFDB] bg-white px-4 py-4 text-sm text-[#52615B]">
          <span className="size-4 animate-spin rounded-full border-2 border-[#CBD5D0] border-t-[#183D35]" />
          {t("indeterminate")}
        </div>
      )}

      {stage === "result" && result && (
        <div className="space-y-5">
          <div className="flex justify-end">
            <Button variant="ghost" type="button" onClick={resetConversion}>
              {uploadT("remove")}
            </Button>
          </div>
          <div className="rounded-xl border border-[#D8DFDB] bg-white p-5">
            <div className="mb-4 flex flex-wrap items-center gap-2">
              <StatusBadge
                tone={
                  result.detection.successfullyParsed ? "neutral" : "warning"
                }
              >
                {capabilityLabel}
              </StatusBadge>
              <StatusBadge tone="warning">{validationLabel}</StatusBadge>
              <StatusBadge>{profileResolutionLabel}</StatusBadge>
            </div>
            <dl className="grid gap-4 text-sm sm:grid-cols-2 lg:grid-cols-4">
              {[
                [t("country"), result.detection.country],
                [t("format"), result.detection.format],
                [t("profile"), result.detection.profile],
                [
                  validation("profileFamily"),
                  result.detection.profileResolution.identifiers.profile_family,
                ],
                [t("version"), result.detection.version],
                [
                  validation("documentType"),
                  result.detection.profileResolution.documentType ||
                    result.detection.profileResolution.selectedProfile?.documentType ||
                    (result.detection.profileResolution.candidates.length === 1
                      ? result.detection.profileResolution.candidates[0].documentType
                      : undefined),
                ],
              ].map(([label, value]) => (
                <div key={label}>
                  <dt className="text-[#65736D]">{label}</dt>
                  <dd className="mt-1 font-semibold text-[#26332F]">
                    {value || t("unknown")}
                  </dd>
                </div>
              ))}
            </dl>
            <h4 className="mt-5 text-sm font-semibold text-[#183D35]">
              {validation("processingStages")}
            </h4>
            <dl className="mt-2 grid gap-3 text-sm sm:grid-cols-2 lg:grid-cols-4">
              {[
                [
                  validation("pdfReceived"),
                  result.detection.pdfReceived,
                ],
                [
                  validation("embeddedFileFound"),
                  result.detection.hybridPdf,
                ],
                [
                  validation("embeddedXmlFound"),
                  result.detection.embeddedXmlDetected,
                ],
                [
                  validation("embeddedXmlExtracted"),
                  result.detection.embeddedXmlExtracted,
                ],
                [
                  "Attachment count",
                  result.detection.embeddedAttachmentCount,
                ],
                [
                  "Attachment names",
                  result.detection.embeddedAttachmentNames.join(", ") || "None",
                ],
                [
                  "XML SHA-256",
                  result.detection.embeddedXmlChecksum || "Not extracted",
                ],
                [
                  "XML relationship",
                  result.detection.embeddedXmlRelationship || "Not applicable",
                ],
                [
                  "XML MIME",
                  result.detection.embeddedXmlMimeType || "Not applicable",
                ],
                [
                  validation("profileIdentified"),
                  result.detection.identifiedProfile,
                ],
                [
                  validation("xmlParsed"),
                  result.detection.successfullyParsed,
                ],
                [
                  validation("profileValidationStatus"),
                  result.validation?.profileStatus || "NOT_RUN",
                ],
                [validation("pdfa3"), result.detection.pdfa3Status],
                ["PDF/A-3 validator", result.detection.pdfa3Validator || "Not configured"],
                ["PDF/A-3 profile", result.detection.pdfa3Profile || "Not identified"],
                ["PDF/A-3 reason", result.detection.pdfa3Reason || "Not run"],
              ].map(([label, value]) => (
                <div key={String(label)} className="rounded-lg bg-[#F7F8F6] p-3">
                  <dt className="text-xs text-[#65736D]">{String(label)}</dt>
                  <dd className="mt-1 font-semibold text-[#26332F]">
                    {typeof value === "boolean"
                      ? value
                        ? validation("yes")
                        : validation("no")
                      : value}
                  </dd>
                </div>
              ))}
            </dl>
            {result.detection.profileResolution.reason && (
              <p className="mt-4 text-sm text-[#52615B]">
                {result.detection.profileResolution.reason}
              </p>
            )}
            <p className="mt-2 text-xs text-[#65736D]">
              {validation("identificationConfidence")}:{" "}
              {result.detection.profileResolution.confidence}
            </p>
            {result.detection.profileResolution.candidates.length > 1 && (
              <ul
                className="mt-3 list-inside list-disc text-sm text-[#52615B]"
                aria-label={validation("profileCandidates")}
              >
                {result.detection.profileResolution.candidates.map(
                  (candidate, index) => (
                    <li key={`${candidate.profile || candidate.syntax}-${index}`}>
                      {[
                        candidate.country,
                        candidate.format,
                        candidate.specification,
                        candidate.profile,
                        candidate.version,
                      ]
                        .filter(Boolean)
                        .join(" · ") || candidate.syntax}
                    </li>
                  ),
                )}
              </ul>
            )}
          </div>

          {result.validation && (
            <section className="rounded-xl border border-[#D8DFDB] bg-white p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h3 className="font-semibold text-[#183D35]">
                  {validation("validationSection")}
                </h3>
                <StatusBadge
                  tone={
                    result.validation.overallStatus === "PASSED"
                      ? "success"
                      : result.validation.overallStatus === "FAILED" ||
                          result.validation.overallStatus ===
                            "EXECUTION_ERROR"
                        ? "error"
                        : "warning"
                  }
                >
                  {result.validation.overallStatus}
                </StatusBadge>
              </div>
              <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2 lg:grid-cols-4">
                {[
                  [validation("syntax"), result.validation.syntaxStatus],
                  [validation("xsd"), result.validation.xsdStatus],
                  [validation("en16931"), result.validation.en16931Status],
                  [validation("crossFieldConsistency"), result.validation.crossFieldStatus],
                  [validation("monetaryConsistency"), result.validation.monetaryConsistencyStatus],
                  [validation("hybridConsistency"), result.validation.hybridConsistencyStatus],
                  [validation("peppol"), result.validation.peppolStatus],
                  [validation("peppolValidation"), result.validation.peppolValidationStatus],
                  [validation("peppolCodeLists"), result.validation.peppolCodeListStatus],
                  [validation("peppolProfile"), result.validation.peppolProfile || "NOT_APPLICABLE"],
                  [validation("peppolRelease"), result.validation.peppolRelease || "NOT_APPLICABLE"],
                  [validation("peppolArtifactVersion"), result.validation.peppolArtifactVersion || "NOT_APPLICABLE"],
                  [validation("peppolDocumentType"), result.validation.peppolDocumentType || "NOT_APPLICABLE"],
                  [validation("peppolBlockReason"), result.validation.peppolBlockReason || "NOT_APPLICABLE"],
                  [validation("countrySpecific"), result.validation.countrySpecificStatus],
                  [validation("countrySpecificCountry"), result.validation.countrySpecificCountry || "NOT_APPLICABLE"],
                  [validation("countrySpecificScope"), result.validation.countrySpecificScope || "NOT_APPLICABLE"],
                  [validation("siUbl"), result.validation.siUblStatus],
                  [validation("siUblVersion"), result.validation.siUblVersion || "NOT_APPLICABLE"],
                  [validation("nlcius"), result.validation.nlciusStatus],
                  [validation("nlciusDocumentType"), result.validation.nlciusDocumentType || "NOT_APPLICABLE"],
                  [validation("gAccount"), result.validation.gAccountStatus],
                  [validation("xrechnung"), result.validation.xrechnungStatus],
                  [validation("xrechnungXsd"), result.validation.xrechnungXsdStatus],
                  [validation("xrechnungEn16931"), result.validation.xrechnungEn16931Status],
                  [validation("xrechnungCius"), result.validation.xrechnungCiusStatus],
                  [validation("xrechnungExtension"), result.validation.xrechnungExtensionStatus],
                  [validation("xrechnungCvd"), result.validation.xrechnungCvdStatus],
                  [validation("xrechnungBlockReason"), result.validation.xrechnungBlockReason || "NOT_APPLICABLE"],
                  [validation("facturx"), result.validation.facturxStatus],
                  [validation("facturxProfile"), result.validation.facturxProfile || "NOT_APPLICABLE"],
                  [validation("facturxValidation"), result.validation.facturxValidationStatus],
                  [validation("facturxBlockReason"), result.validation.facturxBlockReason || "NOT_APPLICABLE"],
                  [validation("zugferd"), result.validation.zugferdStatus],
                  [validation("pdfa3"), result.validation.pdfa3Status],
                  [validation("fatturapa"), result.validation.fatturapaStatus],
                  [validation("fatturapaProfile"), result.validation.fatturapaProfile || "NOT_APPLICABLE"],
                  [validation("fatturapaBusinessRules"), result.validation.fatturapaBusinessRuleStatus],
                  [validation("fatturapaCodeLists"), result.validation.fatturapaCodeListStatus],
                  [validation("fatturapaBlockReason"), result.validation.fatturapaBlockReason || "NOT_APPLICABLE"],
                  [validation("ebinterface"), result.validation.ebinterfaceStatus],
                  [validation("ebinterfaceVersion"), result.validation.ebinterfaceVersion || "NOT_APPLICABLE"],
                  [validation("facturae"), result.validation.facturaeStatus],
                  [validation("facturaeVersion"), result.validation.facturaeVersion || "NOT_APPLICABLE"],
                  [validation("facturaeValidation"), result.validation.facturaeValidationStatus],
                  [validation("facturaeXsd"), result.validation.facturaeXsdStatus],
                  [validation("facturaeBusinessRules"), result.validation.facturaeBusinessRuleStatus],
                  [validation("facturaeCodeLists"), result.validation.facturaeCodeListStatus],
                  [validation("facturaeSignature"), result.validation.facturaeSignatureStatus],
                  [validation("facturaeBlockReason"), result.validation.facturaeBlockReason || "NOT_APPLICABLE"],
                  [validation("isdoc"), result.validation.isdocStatus],
                  [validation("isdocVersion"), result.validation.isdocVersion || "NOT_APPLICABLE"],
                  [validation("isdocDocumentType"), result.validation.isdocDocumentType || "NOT_APPLICABLE"],
                  [validation("isdocSignature"), result.validation.isdocSignatureStatus],
                  [validation("isdocBlockReason"), result.validation.isdocBlockReason || "NOT_APPLICABLE"],
                  [validation("eslog"), result.validation.eslogStatus],
                  [validation("eslogVersion"), result.validation.eslogVersion || "NOT_APPLICABLE"],
                  [validation("eslogXsd"), result.validation.eslogXsdStatus],
                  [validation("eslogBusinessRules"), result.validation.eslogBusinessRuleStatus],
                  [validation("eslogCodeLists"), result.validation.eslogCodeListStatus],
                  [validation("eslogSignature"), result.validation.eslogSignatureStatus],
                  [validation("eslogBlockReason"), result.validation.eslogBlockReason || "NOT_APPLICABLE"],
                  [validation("ksef"), result.validation.ksefStatus],
                  [validation("ksefVersion"), result.validation.ksefVersion || "NOT_APPLICABLE"],
                  [validation("ksefSchema"), result.validation.ksefSchemaStatus],
                  [validation("ksefBusinessRules"), result.validation.ksefBusinessRuleStatus],
                  [validation("ksefCodeLists"), result.validation.ksefCodeListStatus],
                  [validation("ksefBlockReason"), result.validation.ksefBlockReason || "NOT_APPLICABLE"],
                  [validation("manifest"), result.validation.manifestStatus],
                  [validation("codeLists"), result.validation.codeListStatus],
                  [validation("profile"), result.validation.profileStatus],
                ].map(([label, value]) => (
                  <div key={label} className="rounded-lg bg-[#F7F8F6] p-3">
                    <dt className="text-xs text-[#65736D]">{label}</dt>
                    <dd className="mt-1 font-semibold text-[#26332F]">{value}</dd>
                  </div>
                ))}
              </dl>
              {(Object.keys(artifactBlockReasons).length > 0 ||
                Object.keys(executedArtifacts).length > 0) && (
                <details className="mt-4 rounded-lg border border-[#E8ECE9] px-3 py-2 text-sm">
                  <summary className="cursor-pointer font-semibold text-[#183D35]">
                    {validation("artifactAccess")}
                  </summary>
                  {Object.keys(artifactBlockReasons).length > 0 && (
                    <ul className="mt-2 space-y-2">
                      {Object.entries(artifactBlockReasons)
                        .sort(([left], [right]) => left.localeCompare(right))
                        .map(([artifactId, reason]) => (
                          <li key={artifactId}>
                            <code className="font-semibold">{artifactId}</code>{" "}
                            <span className="text-[#8A4B08]">
                              {artifactStates[artifactId]}
                            </span>
                            <span>: {reason}</span>
                          </li>
                        ))}
                    </ul>
                  )}
                  {Object.keys(executedArtifacts).length > 0 && (
                    <ul className="mt-3 space-y-1">
                      {Object.entries(executedArtifacts)
                        .sort(([left], [right]) => left.localeCompare(right))
                        .map(([artifactId, version]) => (
                          <li key={artifactId}>
                            {validation("artifactTrace")}:{" "}
                            <code>{artifactId}@{version}</code>
                            {artifactChecksums[artifactId] && (
                              <span className="break-all">
                                {" "}
                                SHA-256{" "}
                                {artifactChecksums[artifactId]}
                              </span>
                            )}
                          </li>
                        ))}
                    </ul>
                  )}
                </details>
              )}
              {(result.validation.errors.length > 0 ||
                result.validation.warnings.length > 0) && (
                <div className="mt-4 space-y-2">
                  {[...result.validation.errors, ...result.validation.warnings].map(
                    (finding, index) => (
                      <div
                        key={`${finding.ruleId || finding.message}-${index}`}
                        className="rounded-lg border border-[#E8ECE9] px-3 py-2 text-sm"
                      >
                        {finding.ruleId && (
                          <strong className="mr-2 text-[#183D35]">
                            {finding.ruleId}
                          </strong>
                        )}
                        <span>{finding.message}</span>
                        {finding.location && (
                          <span className="ml-2 text-xs text-[#65736D]">
                            {finding.location}
                          </span>
                        )}
                      </div>
                    ),
                  )}
                </div>
              )}
              {result.validation.errors.length === 0 &&
                result.validation.warnings.length === 0 && (
                  <p className="mt-4 text-sm text-[#65736D]">
                    {validation("noFindings")}
                  </p>
                )}
            </section>
          )}

          <InvoicePreview invoice={result.invoice} />

          <div className="rounded-xl border border-[#D8DFDB] bg-white p-5">
            <h3 className="font-semibold text-[#183D35]">{t("pdfSettings")}</h3>
            <p className="mt-1 text-sm text-[#65736D]">
              {t("pdfSettingsDescription")}
            </p>
            <label
              className="mt-4 block text-sm font-medium text-[#26332F]"
              htmlFor="pdf-language"
            >
              {t("pdfSettings")}
            </label>
            <select
              id="pdf-language"
              value={pdfLanguage}
              onChange={(event) =>
                setPdfLanguage(event.target.value as PdfLanguage)
              }
              className="mt-2 w-full max-w-xs rounded-lg border border-[#CBD5D0] bg-white px-3 py-3 text-sm"
            >
              {pdfLanguages.map((language) => (
                <option key={language.value} value={language.value}>
                  {pdfT(language.value)}
                </option>
              ))}
            </select>
            <label
              className="mt-4 block text-sm font-medium text-[#26332F]"
              htmlFor="pdf-output-format"
            >
              PDF output
            </label>
            <select
              id="pdf-output-format"
              value={pdfOutputFormat}
              onChange={(event) =>
                setPdfOutputFormat(event.target.value as "ordinary" | "pdfa3")
              }
              className="mt-2 w-full max-w-xs rounded-lg border border-[#CBD5D0] bg-white px-3 py-3 text-sm"
            >
              <option value="ordinary">Ordinary readable PDF</option>
              <option value="pdfa3">PDF/A-3B with embedded source XML</option>
            </select>
            <div className="mt-5 flex flex-wrap gap-3">
              <Button onClick={generatePdf} disabled={pdfLoading}>
                <CheckCircle2 className="size-4" />
                {t("generate")}
              </Button>
            </div>
          </div>
        </div>
      )}

      {stage === "pdf" && (
        <>
          <p className="mb-3 text-sm font-semibold text-[#65736D]">
            {pdfResult?.outputType === "pdfa3-with-embedded-xml"
              ? pdfResult.pdfa3Verification === "PASSED"
                ? "Generated output: independently verified PDF/A-3B with embedded XML"
                : `Generated PDF/A-3 candidate with embedded XML — verification ${pdfResult.pdfa3Verification || "NOT_RUN"} (not claimed conformant)`
              : "Generated output: ordinary readable PDF (not claimed as PDF/A-3)"}
          </p>
          {pdfResult?.outputType === "pdfa3-with-embedded-xml" &&
            pdfResult.pdfa3Verification !== "PASSED" &&
            pdfResult.pdfa3Reason && (
              <p
                role="alert"
                className="mb-3 rounded-lg border border-[#E6B8B8] bg-[#FFF2F2] px-4 py-3 text-sm text-[#A52A2A]"
              >
                Verification error: {pdfResult.pdfa3Reason}
              </p>
            )}
          <PdfViewer
            blob={pdfResult?.blob || null}
            fileName={pdfResult?.fileName || ""}
            onDownload={downloadPdf}
            onRegenerate={generatePdf}
            onBack={() => setStage("result")}
            isLoading={pdfLoading}
            error={error}
          />
        </>
      )}
      {downloaded && stage === "pdf" && (
        <p className="mt-3 text-sm text-[#21845A]" role="status">
          {t("downloadSuccess")}
        </p>
      )}
    </section>
  );
}
