"use client";

import { useTranslations } from "next-intl";

export function Footer() {
  const t = useTranslations("footer");
  return (
    <footer className="border-t border-[#E8ECE9] bg-white">
      <div className="mx-auto grid max-w-7xl gap-8 px-5 py-10 sm:px-8 md:grid-cols-[1fr_auto]">
        <div>
          <p className="font-semibold text-[#183D35]">INVOXA</p>
          <p className="mt-3 max-w-md text-sm leading-6 text-[#65736D]">
            {t("description")}
          </p>
        </div>
        <nav
          className="grid grid-cols-2 gap-x-8 gap-y-3 text-sm text-[#52615B]"
          aria-label="Footer navigation"
        >
          <a href="#formats">{t("formats")}</a>
          <a href="#privacy">{t("privacy")}</a>
          <span>{t("terms")}</span>
          <span>{t("contact")}</span>
        </nav>
      </div>
      <p className="border-t border-[#E8ECE9] px-5 py-4 text-center text-xs text-[#65736D] sm:px-8">
        {t("placeholder")}
      </p>
    </footer>
  );
}
