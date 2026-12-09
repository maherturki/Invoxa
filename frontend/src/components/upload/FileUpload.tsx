"use client";

import { FileText, Upload, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { useRef, useState } from "react";
import { fileConfig } from "@/config/invoxa";
import { Button } from "@/components/ui/Button";

interface FileUploadProps {
  file: File | null;
  onFileChange: (file: File | null) => void;
  onConvert: () => void;
  onCancel: () => void;
  busy: boolean;
  progress: number | null;
}

export function FileUpload({
  file,
  onFileChange,
  onConvert,
  onCancel,
  busy,
  progress,
}: FileUploadProps) {
  const t = useTranslations("upload");
  const inputRef = useRef<HTMLInputElement>(null);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);

  function validate(candidate: File) {
    const extension = candidate.name
      .toLowerCase()
      .slice(candidate.name.lastIndexOf("."));
    if (!fileConfig.acceptedExtensions.includes(extension)) {
      setError(t("unsupported"));
      return;
    }
    if (candidate.size > fileConfig.maxFileSizeBytes) {
      setError(t("tooLarge"));
      return;
    }
    setError("");
    onFileChange(candidate);
  }

  return (
    <div className="rounded-2xl border border-[#D8DFDB] bg-white p-4 shadow-[0_12px_40px_rgba(24,61,53,0.08)] sm:p-6">
      <div
        className={`relative flex min-h-52 flex-col items-center justify-center rounded-xl border-2 border-dashed px-5 py-8 text-center transition-colors ${dragging ? "border-[#527D6A] bg-[#EEF4F0]" : "border-[#CBD5D0] bg-[#F7F8F6]"}`}
        onDragEnter={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragOver={(event) => event.preventDefault()}
        onDragLeave={() => setDragging(false)}
        onDrop={(event) => {
          event.preventDefault();
          setDragging(false);
          const candidate = event.dataTransfer.files[0];
          if (candidate) validate(candidate);
        }}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".xml,.pdf,application/xml,text/xml,application/pdf"
          className="sr-only"
          onChange={(event) => {
            const candidate = event.target.files?.[0];
            if (candidate) validate(candidate);
          }}
        />
        <Upload className="mb-4 size-7 text-[#527D6A]" aria-hidden="true" />
        <p className="font-semibold text-[#183D35]">{t("drop")}</p>
        <p className="mt-2 max-w-sm text-sm text-[#65736D]">{t("guidance")}</p>
        <Button
          type="button"
          variant="secondary"
          className="mt-5"
          onClick={() => inputRef.current?.click()}
          disabled={busy}
        >
          {t("browse")}
        </Button>
      </div>

      {error && (
        <p role="alert" className="mt-3 text-sm font-medium text-[#A52A2A]">
          {error}
        </p>
      )}

      {file && (
        <div className="mt-4 rounded-xl border border-[#E1E7E3] p-4">
          <div className="flex items-start gap-3">
            <div className="grid size-10 shrink-0 place-items-center rounded-lg bg-[#E8ECE9] text-[#183D35]">
              <FileText className="size-5" />
            </div>
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-semibold text-[#26332F]">
                {file.name}
              </p>
              <p className="mt-1 text-xs text-[#65736D]">
                {(file.size / 1024 / 1024).toFixed(2)} MB
              </p>
              {busy && progress !== null && (
                <div
                  className="mt-3 h-2 overflow-hidden rounded-full bg-[#E8ECE9]"
                  role="progressbar"
                  aria-valuenow={progress}
                  aria-valuemin={0}
                  aria-valuemax={100}
                >
                  <div
                    className="h-full bg-[#527D6A]"
                    style={{ width: `${progress}%` }}
                  />
                </div>
              )}
            </div>
            <button
              type="button"
              className="grid size-9 place-items-center rounded-md text-[#65736D] hover:bg-[#E8ECE9]"
              onClick={() => onFileChange(null)}
              aria-label={t("remove")}
              disabled={busy}
            >
              <X className="size-4" />
            </button>
          </div>
        </div>
      )}

      <div className="mt-5 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        {busy && (
          <Button type="button" variant="ghost" onClick={onCancel}>
            {t("cancel")}
          </Button>
        )}
        <Button type="button" onClick={onConvert} disabled={!file || busy}>
          {busy ? t("processing") : t("convert")}
        </Button>
      </div>
      <p className="mt-4 text-xs leading-5 text-[#65736D]">{t("demoNotice")}</p>
    </div>
  );
}
