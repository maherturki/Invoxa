"use client";

import { useEffect, useRef } from "react";
import { useTranslations } from "next-intl";
import { Button } from "@/components/ui/Button";

interface PdfViewerProps {
  blob: Blob | null;
  fileName: string;
  onDownload: (url: string) => void;
  onRegenerate: () => void;
  onBack: () => void;
  isLoading: boolean;
  error: string;
}

export function PdfViewer({
  blob,
  fileName,
  onDownload,
  onRegenerate,
  onBack,
  isLoading,
  error,
}: PdfViewerProps) {
  const t = useTranslations("pdfPreview");
  const workflow = useTranslations("workflow");
  const previewRef = useRef<HTMLObjectElement | null>(null);
  const urlRef = useRef<string | null>(null);

  useEffect(() => {
    if (!blob) return;
    const objectUrl = URL.createObjectURL(blob);
    const previewElement = previewRef.current;
    urlRef.current = objectUrl;
    previewElement?.setAttribute("data", objectUrl);
    return () => {
      URL.revokeObjectURL(objectUrl);
      if (urlRef.current === objectUrl) urlRef.current = null;
      previewElement?.removeAttribute("data");
    };
  }, [blob]);

  return (
    <section className="rounded-xl border border-[#D8DFDB] bg-white">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E8ECE9] px-5 py-4">
        <div>
          <h3 className="font-semibold text-[#183D35]">{t("title")}</h3>
          {fileName && (
            <p className="mt-1 text-xs text-[#65736D]">{fileName}</p>
          )}
        </div>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={onBack}>
            {workflow("back")}
          </Button>
          {blob && (
            <Button
              onClick={() => {
                if (urlRef.current) onDownload(urlRef.current);
              }}
            >
              {workflow("download")}
            </Button>
          )}
        </div>
      </header>
      <div className="min-h-[420px] bg-[#EEF1EF] p-3 sm:p-5">
        {error ? (
          <div
            role="alert"
            className="grid min-h-[420px] place-items-center px-5 text-center text-sm text-[#A52A2A]"
          >
            <div>
              <p>{error}</p>
              <Button
                variant="secondary"
                className="mt-4"
                disabled={isLoading}
                onClick={onRegenerate}
              >
                {workflow("regenerate")}
              </Button>
            </div>
          </div>
        ) : isLoading ? (
          <div
            aria-live="polite"
            className="grid min-h-[420px] place-items-center text-sm text-[#52615B]"
          >
            <span className="flex items-center gap-3">
              <span className="size-4 animate-spin rounded-full border-2 border-[#CBD5D0] border-t-[#183D35]" />
              {workflow("generating")}
            </span>
          </div>
        ) : blob ? (
          <object
            ref={previewRef}
            type="application/pdf"
            className="h-[70vh] min-h-[420px] w-full rounded-md bg-white"
            aria-label={t("title")}
          >
            <p className="p-5 text-sm text-[#26332F]">{t("error")}</p>
          </object>
        ) : (
          <div className="grid min-h-[420px] place-items-center px-5 text-center">
            <div className="max-w-md">
              <p className="font-semibold text-[#183D35]">
                {t("realUnavailable")}
              </p>
              <p className="mt-2 text-sm text-[#65736D]">{t("privacy")}</p>
              <Button
                variant="secondary"
                className="mt-5"
                onClick={onRegenerate}
              >
                {workflow("regenerate")}
              </Button>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
