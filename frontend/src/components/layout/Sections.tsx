"use client";

import { ChevronDown, FileCheck2, Search, Upload } from "lucide-react";
import { useTranslations } from "next-intl";
import { formatGroups } from "@/config/invoxa";
import { StatusBadge } from "@/components/ui/StatusBadge";

export function HowSection() {
  const t = useTranslations("how");
  const items = [
    { icon: Upload, title: t("step1Title"), text: t("step1Text") },
    { icon: Search, title: t("step2Title"), text: t("step2Text") },
    { icon: FileCheck2, title: t("step3Title"), text: t("step3Text") },
  ];
  return (
    <section id="how" className="scroll-mt-24 py-20">
      <h2 className="text-3xl font-semibold text-[#183D35]">{t("title")}</h2>
      <div className="mt-8 grid gap-4 md:grid-cols-3">
        {items.map((item, index) => (
          <article
            key={item.title}
            className="rounded-xl border border-[#D8DFDB] bg-white p-6"
          >
            <div className="flex items-center justify-between">
              <item.icon className="size-6 text-[#527D6A]" />
              <span className="text-sm font-semibold text-[#91A098]">
                0{index + 1}
              </span>
            </div>
            <h3 className="mt-6 font-semibold text-[#183D35]">{item.title}</h3>
            <p className="mt-2 text-sm leading-6 text-[#65736D]">{item.text}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

export function FormatsSection() {
  const t = useTranslations("formats");
  return (
    <section
      id="formats"
      className="scroll-mt-24 border-y border-[#E8ECE9] bg-white py-20"
    >
      <div className="mx-auto max-w-7xl px-5 sm:px-8">
        <h2 className="text-3xl font-semibold text-[#183D35]">{t("title")}</h2>
        <p className="mt-3 max-w-2xl text-[#65736D]">{t("description")}</p>
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {formatGroups.map((group) => (
            <article
              key={group.countryKey}
              className="rounded-xl border border-[#D8DFDB] p-5"
            >
              <h3 className="font-semibold text-[#183D35]">
                {t(
                  group.countryKey.replace("formats.", "") as
                    | "germany"
                    | "france"
                    | "belgium"
                    | "italy"
                    | "latvia"
                    | "slovakia"
                    | "ireland"
                    | "bulgaria",
                )}
              </h3>
              <ul className="mt-4 space-y-3">
                {group.formats.map((format) => (
                  <li
                    key={format.name}
                    className="flex items-center justify-between gap-3 text-sm"
                  >
                    <span className="text-[#26332F]">{format.name}</span>
                    <StatusBadge tone="neutral">
                      {t(format.status as "supported" | "partial" | "planned")}
                    </StatusBadge>
                  </li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}

export function PrivacySection() {
  const t = useTranslations("privacy");
  const items = [
    t("account"),
    t("storage"),
    t("temporary"),
    t("ai"),
    t("preserved"),
  ];
  return (
    <section id="privacy" className="scroll-mt-24 py-20">
      <div className="rounded-2xl bg-[#183D35] px-6 py-9 text-white sm:px-10">
        <h2 className="text-3xl font-semibold">{t("title")}</h2>
        <p className="mt-3 max-w-2xl text-[#DDE7E2]">{t("description")}</p>
        <ul className="mt-8 grid gap-3 sm:grid-cols-2">
          {items.map((item) => (
            <li
              key={item}
              className="rounded-lg border border-white/15 bg-white/5 px-4 py-3 text-sm"
            >
              {item}
            </li>
          ))}
        </ul>
        <p className="mt-6 text-xs text-[#C3D2CB]">{t("caution")}</p>
      </div>
    </section>
  );
}

export function FAQSection() {
  const t = useTranslations("faq");
  const items = t.raw("items") as Array<{ q: string; a: string }>;
  return (
    <section id="faq" className="scroll-mt-24 py-20">
      <h2 className="text-3xl font-semibold text-[#183D35]">{t("title")}</h2>
      <div className="mt-8 divide-y divide-[#E1E7E3] border-y border-[#E1E7E3]">
        {items.map((item) => (
          <details key={item.q} className="group py-1">
            <summary className="flex cursor-pointer list-none items-center justify-between gap-4 py-5 font-semibold text-[#26332F] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#527D6A]">
              {item.q}
              <ChevronDown className="size-5 shrink-0 text-[#527D6A] transition-transform group-open:rotate-180" />
            </summary>
            <p className="max-w-3xl pb-5 text-sm leading-7 text-[#65736D]">
              {item.a}
            </p>
          </details>
        ))}
      </div>
    </section>
  );
}
