import { notFound } from "next/navigation";
import { NextIntlClientProvider } from "next-intl";
import { getMessages } from "next-intl/server";
import type { Metadata } from "next";
import { isLocale, locales } from "@/i18n/request";

export function generateStaticParams() {
  return ["en", "fr", "de", "it", "nl"].map((locale) => ({ locale }));
}

export const metadata: Metadata = {
  title: "INVOXA",
  description: "Make every electronic invoice readable.",
  alternates: {
    languages: Object.fromEntries(
      locales.map((locale) => [locale, `/${locale}`]),
    ),
  },
};

export default async function LocaleLayout({
  children,
  params,
}: Readonly<{
  children: React.ReactNode;
  params: Promise<{ locale: string }>;
}>) {
  const { locale } = await params;
  if (!isLocale(locale)) notFound();

  const messages = await getMessages();
  return (
    <NextIntlClientProvider locale={locale} messages={messages}>
      {children}
    </NextIntlClientProvider>
  );
}
