"use client";

import { useTranslations } from "next-intl";
import type { InvoicePreviewData } from "@/types/invoice";
import { StatusBadge } from "@/components/ui/StatusBadge";

function DataRow({ label, value }: { label: string; value?: string }) {
  if (!value) return null;
  return (
    <div className="grid grid-cols-[minmax(7rem,40%)_1fr] gap-3 border-b border-[#EEF1EF] py-2 text-sm">
      <span className="text-[#65736D]">{label}</span>
      <span className="break-words font-medium text-[#26332F]">{value}</span>
    </div>
  );
}

export function InvoicePreview({ invoice }: { invoice: InvoicePreviewData }) {
  const t = useTranslations("invoice");
  const empty =
    invoice.lines.length === 0 &&
    invoice.taxes.length === 0 &&
    !invoice.invoiceNumber;

  return (
    <article className="overflow-hidden rounded-xl border border-[#D8DFDB] bg-white">
      <header className="flex flex-wrap items-start justify-between gap-4 border-b border-[#E8ECE9] px-5 py-5 sm:px-7">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[#527D6A]">
            {t("header")}
          </p>
          <h3 className="mt-1 text-2xl font-semibold text-[#183D35]">
            {invoice.documentTitle || t("header")}
          </h3>
        </div>
        {empty && <StatusBadge tone="neutral">{t("demoLabel")}</StatusBadge>}
      </header>

      {empty ? (
        <p className="px-5 py-10 text-sm text-[#65736D] sm:px-7">
          {t("noData")}
        </p>
      ) : (
        <div className="grid gap-6 px-5 py-6 sm:px-7 md:grid-cols-2">
          <section>
            <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
              {t("seller")}
            </h4>
            <DataRow label={t("number")} value={invoice.seller.name} />
            {invoice.seller.address?.map((line, index) => (
              <DataRow key={index} label="" value={line} />
            ))}
          </section>
          <section>
            <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
              {t("buyer")}
            </h4>
            <DataRow label={t("number")} value={invoice.buyer.name} />
            {invoice.buyer.address?.map((line, index) => (
              <DataRow key={index} label="" value={line} />
            ))}
          </section>
          <section className="md:col-span-2">
            <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
              {t("details")}
            </h4>
            <DataRow label={t("number")} value={invoice.invoiceNumber} />
            <DataRow label={t("issueDate")} value={invoice.issueDate} />
            <DataRow label={t("dueDate")} value={invoice.dueDate} />
            <DataRow label={t("currency")} value={invoice.currency} />
            <DataRow label={t("purchaseOrder")} value={invoice.purchaseOrder} />
          </section>
          {invoice.lines.length > 0 && (
            <section className="md:col-span-2">
              <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
                {t("lines")}
              </h4>
              <div className="space-y-3">
                {invoice.lines.map((line, index) => (
                  <div
                    key={index}
                    className="rounded-lg border border-[#E8ECE9] p-4"
                  >
                    <p className="font-medium text-[#26332F]">
                      {line.description}
                    </p>
                    <div className="mt-3 grid grid-cols-2 gap-2 text-sm sm:grid-cols-4">
                      {line.quantity && (
                        <span>
                          {t("quantity")}: {line.quantity}
                        </span>
                      )}
                      {line.unitPrice && (
                        <span>
                          {t("unitPrice")}: {line.unitPrice}
                        </span>
                      )}
                      {line.netAmount && (
                        <span>
                          {t("netAmount")}: {line.netAmount}
                        </span>
                      )}
                      {line.taxAmount && (
                        <span>
                          {t("tax")}: {line.taxAmount}
                        </span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}
          {(invoice.totals.netAmount ||
            invoice.totals.grossAmount ||
            invoice.totals.amountDue) && (
            <section className="md:col-span-2">
              <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
                {t("totals")}
              </h4>
              <DataRow
                label={t("netAmount")}
                value={invoice.totals.netAmount}
              />
              <DataRow label={t("tax")} value={invoice.totals.taxAmount} />
              <DataRow
                label={t("grossAmount")}
                value={invoice.totals.grossAmount}
              />
              <DataRow
                label={t("amountDue")}
                value={invoice.totals.amountDue}
              />
            </section>
          )}
        </div>
      )}
    </article>
  );
}
