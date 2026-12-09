"use client";

import { useEffect, useMemo } from "react";
import { useTranslations } from "next-intl";
import { Button } from "@/components/ui/Button";

interface PdfViewerProps {
  blob: Blob | null;
  fileName: string;
  onDownload: () => void;
  onRegenerate: () => void;
  onBack: () => void;
}

export function PdfViewer({
  blob,
  fileName,
  onDownload,
  onRegenerate,
  onBack,
}: PdfViewerProps) {
  const t = useTranslations("pdfPreview");
  const workflow = useTranslations("workflow");
  const url = useMemo(() => (blob ? URL.createObjectURL(blob) : null), [blob]);

  useEffect(
    () => () => {
      if (url) URL.revokeObjectURL(url);
    },
    [url],
  );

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
          {blob && <Button onClick={onDownload}>{workflow("download")}</Button>}
        </div>
      </header>
      <div className="min-h-[420px] bg-[#EEF1EF] p-3 sm:p-5">
        {url ? (
          <object
            data={url}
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
