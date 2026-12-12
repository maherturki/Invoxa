export const fileConfig = {
  maxFileSizeBytes: 25 * 1024 * 1024,
  acceptedExtensions: [".xml", ".pdf"],
  acceptedMimeTypes: ["text/xml", "application/xml", "application/pdf"],
};

export const pdfLanguages = [
  { value: "en", labelKey: "pdfLanguages.en" },
  { value: "fr", labelKey: "pdfLanguages.fr" },
  { value: "de", labelKey: "pdfLanguages.de" },
  { value: "it", labelKey: "pdfLanguages.it" },
  { value: "nl", labelKey: "pdfLanguages.nl" },
] as const;

export type PdfLanguage = (typeof pdfLanguages)[number]["value"];

export const formatGroups = [
  {
    countryKey: "formats.germany",
    formats: [
      { name: "XRechnung", status: "partial" },
      { name: "ZUGFeRD", status: "partial" },
    ],
  },
  {
    countryKey: "formats.france",
    formats: [
      { name: "Factur-X", status: "partial" },
      { name: "UBL", status: "supported" },
      { name: "CII", status: "supported" },
    ],
  },
  {
    countryKey: "formats.belgium",
    formats: [
      { name: "Peppol BIS Billing 3.0", status: "partial" },
      { name: "UBL", status: "supported" },
    ],
  },
  {
    countryKey: "formats.italy",
    formats: [    { name: "FatturaPA", status: "partial" }],
  },
  {
    countryKey: "formats.latvia",
    formats: [
      { name: "EN 16931 / Peppol BIS Billing 3.0", status: "partial" },
    ],
  },
  {
    countryKey: "formats.slovakia",
    formats: [
      { name: "EN 16931 / Peppol BIS Billing 3.0", status: "partial" },
    ],
  },
  {
    countryKey: "formats.ireland",
    formats: [
      { name: "Peppol BIS Billing 3.0", status: "partial" },
    ],
  },
  {
    countryKey: "formats.bulgaria",
    formats: [
      { name: "EN 16931 / Peppol BIS Billing 3.0", status: "partial" },
    ],
  },
] as const;
