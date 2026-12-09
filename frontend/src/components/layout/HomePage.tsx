"use client";

import { ShieldCheck } from "lucide-react";
import { useTranslations } from "next-intl";
import { Navbar } from "@/components/navigation/Navbar";
import { ConversionWorkspace } from "@/features/conversion/ConversionWorkspace";
import {
  FAQSection,
  FormatsSection,
  HowSection,
  PrivacySection,
} from "@/components/layout/Sections";
import { Footer } from "@/components/layout/Footer";

export function HomePage() {
  const t = useTranslations("hero");
  return (
    <>
      <Navbar />
      <main>
        <section className="border-b border-[#E8ECE9] bg-[#F7F8F6]">
          <div className="mx-auto grid max-w-7xl items-center gap-10 px-5 py-14 sm:px-8 lg:grid-cols-[0.9fr_1.1fr] lg:py-20">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[#527D6A]">
                {t("eyebrow")}
              </p>
              <h1 className="mt-4 max-w-xl text-4xl font-semibold leading-[1.08] tracking-tight text-[#183D35] sm:text-5xl lg:text-6xl">
                {t("title")}
              </h1>
              <p className="mt-6 max-w-xl text-lg leading-8 text-[#52615B]">
                {t("description")}
              </p>
              <div className="mt-6 flex items-start gap-3 text-sm text-[#65736D]">
                <ShieldCheck className="mt-0.5 size-5 shrink-0 text-[#21845A]" />
                <div>
                  <p>{t("privacy")}</p>
                  <p className="mt-1">{t("formats")}</p>
                </div>
              </div>
            </div>
            <ConversionWorkspace />
          </div>
        </section>
        <div className="mx-auto max-w-7xl px-5 sm:px-8">
          <HowSection />
        </div>
        <FormatsSection />
        <div className="mx-auto max-w-7xl px-5 sm:px-8">
          <PrivacySection />
          <FAQSection />
        </div>
      </main>
      <Footer />
    </>
  );
}
