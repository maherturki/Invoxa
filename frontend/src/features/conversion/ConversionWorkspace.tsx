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
  const [progress, setProgress] = useState<number | null>(null);
  const [result, setResult] = useState<ConversionResult | null>(null);
  const [pdfLanguage, setPdfLanguage] = useState<PdfLanguage>("en");
  const [pdfResult, setPdfResult] = useState<PdfResult | null>(null);
  const [pdfLoading, setPdfLoading] = useState(false);
  const [downloaded, setDownloaded] = useState(false);
  const [error, setError] = useState("");
  const controllerRef = useRef<AbortController | null>(null);
  const progressRef = useRef<number | null>(null);
  const sessionIdRef = useRef<string | null>(null);

  useEffect(
    () => () => {
      controllerRef.current?.abort();
      if (sessionIdRef.current) {
        void deleteConversion(sessionIdRef.current);
      }
    },
    [],
  );

  useEffect(() => {
    if (stage !== "processing") return;
    progressRef.current = 12;
    const timer = window.setInterval(() => {
      progressRef.current = Math.min((progressRef.current || 12) + 14, 86);
      setProgress(progressRef.current);
    }, 260);
    return () => window.clearInterval(timer);
  }, [stage]);

  async function convert() {
    if (!file) return;
    setError("");
    setResult(null);
    setPdfResult(null);
    setDownloaded(false);
    setStage("uploading");
    setProgress(8);
    const controller = new AbortController();
    controllerRef.current = controller;
    window.setTimeout(() => setStage("processing"), 220);

    try {
      const next = await requestConversion(file, controller.signal);
      sessionIdRef.current = next.sessionId;
      setProgress(100);
      setResult(next);
      setStage("result");
    } catch (caught) {
      if (caught instanceof DOMException && caught.name === "AbortError")
        return;
      setError(
        caught instanceof Error ? caught.message : t("processingFailed"),
      );
      setStage("initial");
    } finally {
      setProgress(null);
    }
  }

  function cancel() {
    controllerRef.current?.abort();
    setStage("initial");
    setProgress(null);
  }

  function resetConversion() {
    controllerRef.current?.abort();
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
      const next = await generatePdfForSession(result.sessionId, pdfLanguage);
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

  const validationLabel = result?.detection.validation
    ? {
        valid: validation("valid"),
        valid_with_warnings: validation("validWithWarnings"),
        validation_failed: validation("validationFailed"),
        unsupported_format: validation("unsupported"),
        parsing_failed: validation("parsingFailed"),
      }[result.detection.validation]
    : "";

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
                  result.detection.processing === "success"
                    ? "success"
                    : "warning"
                }
              >
                {validationLabel}
              </StatusBadge>
            </div>
            <dl className="grid gap-4 text-sm sm:grid-cols-2 lg:grid-cols-4">
              {[
                [t("country"), result.detection.country],
                [t("format"), result.detection.format],
                [t("profile"), result.detection.profile],
                [t("version"), result.detection.version],
              ].map(([label, value]) => (
                <div key={label}>
                  <dt className="text-[#65736D]">{label}</dt>
                  <dd className="mt-1 font-semibold text-[#26332F]">
                    {value || t("unknown")}
                  </dd>
                </div>
              ))}
            </dl>
            {result.detection.error && (
              <p className="mt-4 flex items-start gap-2 border-t border-[#EEF1EF] pt-4 text-sm text-[#65736D]">
                <AlertCircle className="mt-0.5 size-4 shrink-0 text-[#A52A2A]" />
                {result.detection.error}
              </p>
            )}
          </div>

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
        <PdfViewer
          blob={pdfResult?.blob || null}
          fileName={pdfResult?.fileName || ""}
          onDownload={downloadPdf}
          onRegenerate={generatePdf}
          onBack={() => setStage("result")}
          isLoading={pdfLoading}
          error={error}
        />
      )}
      {downloaded && stage === "pdf" && (
        <p className="mt-3 text-sm text-[#21845A]" role="status">
          {t("downloadSuccess")}
        </p>
      )}
    </section>
  );
}
