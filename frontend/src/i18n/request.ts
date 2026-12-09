import { getRequestConfig } from "next-intl/server";

export const locales = ["en", "fr", "de", "it", "nl"] as const;
export type Locale = (typeof locales)[number];
export const defaultLocale: Locale = "en";

export function isLocale(value: string): value is Locale {
  return locales.includes(value as Locale);
}

export default getRequestConfig(async ({ locale }) => ({
  locale: locale || defaultLocale,
  messages: (await import(`@/messages/${locale || defaultLocale}.json`))
    .default,
}));
