"use client";

import { useTranslations } from "next-intl";
import { StatusBadge } from "@/components/ui/StatusBadge";
import type { DocumentType, InvoicePreviewData } from "@/types/invoice";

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
  const documentTypeLabels: Record<DocumentType, string> = {
    invoice: t("documentTypes.invoice"),
    credit_note: t("documentTypes.creditNote"),
    debit_note: t("documentTypes.debitNote"),
    correction: t("documentTypes.correction"),
    cancellation: t("documentTypes.cancellation"),
    reversal: t("documentTypes.reversal"),
    proforma: t("documentTypes.proforma"),
    advance: t("documentTypes.advance"),
    self_billed: t("documentTypes.selfBilled"),
    other: t("documentTypes.other"),
    unknown: t("documentTypes.unknown"),
  };
  const empty =
    invoice.lines.length === 0 &&
    invoice.taxes.length === 0 &&
    !invoice.invoiceNumber &&
    !invoice.seller.name &&
    !invoice.buyer.name &&
    (!invoice.documentType || invoice.documentType === "unknown") &&
    !invoice.sourceDocumentTypeCode &&
    !invoice.sourceDocumentTypeDescription &&
    !invoice.correctionReason &&
    !invoice.correctionTypeCode &&
    !invoice.correctionPeriod &&
    !invoice.correctedInvoiceNumber &&
    !invoice.delivery &&
    !invoice.documentReferences?.length &&
    !invoice.precedingInvoiceReferences?.length &&
    !invoice.sourceCurrencyAmounts?.length;
  const paymentDetails =
    invoice.payments.length > 0
      ? invoice.payments
      : invoice.payment
        ? [invoice.payment]
        : [];
  const hasSupplementalData = Boolean(
    invoice.notes?.length ||
    invoice.references?.length ||
    invoice.documentReferences?.length ||
    invoice.precedingInvoiceReferences?.length ||
    invoice.supportingDocuments?.length ||
    invoice.unmappedFields?.length,
  );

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
            <DataRow label={t("taxId")} value={invoice.seller.taxId} />
            <DataRow label={t("vatId")} value={invoice.seller.vatId} />
            <DataRow label={t("email")} value={invoice.seller.email} />
            <DataRow label={t("phone")} value={invoice.seller.phone} />
            <DataRow
              label={t("countryCode")}
              value={invoice.seller.countryCode}
            />
          </section>
          <section>
            <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
              {t("buyer")}
            </h4>
            <DataRow label={t("number")} value={invoice.buyer.name} />
            {invoice.buyer.address?.map((line, index) => (
              <DataRow key={index} label="" value={line} />
            ))}
            <DataRow label={t("taxId")} value={invoice.buyer.taxId} />
            <DataRow label={t("vatId")} value={invoice.buyer.vatId} />
            <DataRow label={t("email")} value={invoice.buyer.email} />
            <DataRow label={t("phone")} value={invoice.buyer.phone} />
            <DataRow
              label={t("countryCode")}
              value={invoice.buyer.countryCode}
            />
          </section>
          <section className="md:col-span-2">
            <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
              {t("details")}
            </h4>
            <DataRow label={t("number")} value={invoice.invoiceNumber} />
            <DataRow
              label={t("documentType")}
              value={
                invoice.documentType
                  ? documentTypeLabels[invoice.documentType]
                  : undefined
              }
            />
            <DataRow
              label={t("sourceDocumentType")}
              value={invoice.sourceDocumentTypeCode || invoice.invoiceType}
            />
            <DataRow
              label={t("sourceDocumentDescription")}
              value={invoice.sourceDocumentTypeDescription}
            />
            <DataRow
              label={t("correctionReason")}
              value={invoice.correctionReason}
            />
            <DataRow
              label={t("correctionType")}
              value={invoice.correctionTypeCode}
            />
            <DataRow
              label={t("correctionPeriod")}
              value={invoice.correctionPeriod}
            />
            <DataRow
              label={t("correctedInvoiceNumber")}
              value={invoice.correctedInvoiceNumber}
            />
            <DataRow label={t("issueDate")} value={invoice.issueDate} />
            <DataRow label={t("dueDate")} value={invoice.dueDate} />
            <DataRow label={t("currency")} value={invoice.currency} />
            <DataRow label={t("purchaseOrder")} value={invoice.purchaseOrder} />
            <DataRow
              label={t("contractReference")}
              value={invoice.contractReference}
            />
            {invoice.sourceCurrencyAmounts?.map((amount, index) => (
              <DataRow
                key={`currency-amount-${index}`}
                label={amount.amountType}
                value={`${amount.amount} ${amount.currency}`}
              />
            ))}
          </section>

          {invoice.delivery && (
            <section className="md:col-span-2">
              <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
                {t("delivery")}
              </h4>
              <DataRow label={t("delivery")} value={invoice.delivery.name} />
              {invoice.delivery.addressLines.map((line, index) => (
                <DataRow
                  key={`delivery-address-${index}`}
                  label=""
                  value={line}
                />
              ))}
              <DataRow
                label={t("countryCode")}
                value={invoice.delivery.countryCode}
              />
              <DataRow
                label={t("deliveryDate")}
                value={invoice.delivery.deliveryDate}
              />
            </section>
          )}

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
                    {(line.precedingDocumentId ||
                      line.precedingDocumentLineId) && (
                      <p className="mt-1 text-xs text-[#65736D]">
                        {t("precedingInvoice")}:{" "}
                        {[
                          line.precedingDocumentId,
                          line.precedingDocumentLineId,
                        ]
                          .filter(Boolean)
                          .join(" · ")}
                      </p>
                    )}
                    {line.productIdentifiers?.map(
                      (identifier, identifierIndex) => (
                        <p
                          key={`${identifier}-${identifierIndex}`}
                          className="mt-1 break-words text-xs text-[#65736D]"
                        >
                          {t("productIdentifiers")}: {identifier}
                        </p>
                      ),
                    )}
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

          {invoice.adjustments.length > 0 && (
            <section className="md:col-span-2">
              <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
                {t("adjustments")}
              </h4>
              {invoice.adjustments.map((adjustment, index) => (
                <DataRow
                  key={index}
                  label={
                    adjustment.kind === "discount" ? t("discount") : t("charge")
                  }
                  value={[
                    adjustment.reason,
                    adjustment.amount
                      ? `${t("amount")}: ${adjustment.amount}`
                      : undefined,
                    adjustment.taxRate
                      ? `${t("tax")}: ${adjustment.taxRate}%`
                      : undefined,
                  ]
                    .filter(Boolean)
                    .join(" · ")}
                />
              ))}
            </section>
          )}

          {(invoice.totals.netAmount ||
            invoice.totals.taxAmount ||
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

          {paymentDetails.length > 0 && (
            <section className="md:col-span-2">
              <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
                {t("payment")}
              </h4>
              {paymentDetails.map((payment, index) => (
                <div
                  key={index}
                  className="mb-3 rounded-lg border border-[#E8ECE9] p-4"
                >
                  <DataRow label={t("iban")} value={payment.iban} />
                  <DataRow label={t("bic")} value={payment.bic} />
                  <DataRow
                    label={t("paymentReference")}
                    value={payment.reference}
                  />
                  <DataRow label={t("paymentTerms")} value={payment.terms} />
                </div>
              ))}
            </section>
          )}

          {hasSupplementalData && (
            <section className="md:col-span-2">
              <h4 className="mb-3 text-sm font-semibold text-[#183D35]">
                {t("notes")}
              </h4>
              {invoice.notes?.map((note, index) => (
                <p key={`note-${index}`} className="mb-2 break-words text-sm">
                  {note}
                </p>
              ))}
              {invoice.references?.map((reference, index) => (
                <DataRow
                  key={`reference-${index}`}
                  label={t("references")}
                  value={reference}
                />
              ))}
              {invoice.precedingInvoiceReferences?.map((reference, index) => (
                <DataRow
                  key={`preceding-invoice-${index}`}
                  label={t("precedingInvoice")}
                  value={[
                    reference.identifier,
                    reference.issueDate,
                    reference.documentTypeCode,
                  ]
                    .filter(Boolean)
                    .join(" · ")}
                />
              ))}
              {invoice.documentReferences
                ?.filter(
                  (reference) =>
                    reference.referenceType !== "preceding_invoice" &&
                    reference.referenceType !== "correction",
                )
                .map((reference, index) => (
                  <DataRow
                    key={`document-reference-${index}`}
                    label={t("references")}
                    value={[reference.identifier, reference.description]
                      .filter(Boolean)
                      .join(" · ")}
                  />
                ))}
              {invoice.supportingDocuments?.map((document, index) => (
                <DataRow
                  key={`document-${index}`}
                  label={t("supportingDocuments")}
                  value={[document.identifier, document.description]
                    .filter(Boolean)
                    .join(" · ")}
                />
              ))}
              {invoice.unmappedFields?.map((field, index) => (
                <div
                  key={`unmapped-${index}`}
                  className="grid gap-1 border-b border-[#EEF1EF] py-2 text-sm sm:grid-cols-[minmax(7rem,30%)_1fr]"
                >
                  <span className="text-[#65736D]">
                    {field.label} · {field.sourcePath}
                  </span>
                  <span className="break-words font-medium text-[#26332F]">
                    {field.value}
                  </span>
                </div>
              ))}
            </section>
          )}
        </div>
      )}
    </article>
  );
}
