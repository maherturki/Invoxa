"use client";

import { Menu, X } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";
import { Link, usePathname, useRouter } from "@/i18n/navigation";
import { locales } from "@/i18n/request";
import { Button } from "@/components/ui/Button";

export function Navbar() {
  const t = useTranslations("navigation");
  const locale = useLocale();
  const [open, setOpen] = useState(false);
  const router = useRouter();
  const pathname = usePathname();

  const links = [
    ["how", "#how"],
    ["formats", "#formats"],
    ["privacy", "#privacy"],
    ["faq", "#faq"],
  ] as const;

  function changeLanguage(event: React.ChangeEvent<HTMLSelectElement>) {
    router.replace(pathname, { locale: event.target.value });
  }

  return (
    <header className="sticky top-0 z-50 border-b border-[#E8ECE9] bg-[#F7F8F6]/95 backdrop-blur">
      <nav
        className="mx-auto flex min-h-16 max-w-7xl items-center justify-between px-5 sm:px-8"
        aria-label="Primary navigation"
      >
        <Link
          href="/"
          className="flex items-center gap-2 text-[#183D35]"
          aria-label="INVOXA home"
        >
          <span className="grid size-9 place-items-center rounded-lg bg-[#183D35] text-sm font-bold text-white">
            I
          </span>
          <span className="font-semibold tracking-tight">{t("brand")}</span>
        </Link>
        <div className="hidden items-center gap-7 md:flex">
          {links.map(([key, href]) => (
            <a
              key={key}
              href={href}
              className="text-sm font-medium text-[#52615B] hover:text-[#183D35]"
            >
              {t(key)}
            </a>
          ))}
          <label className="sr-only" htmlFor="website-language">
            {t("language")}
          </label>
          <select
            id="website-language"
            onChange={changeLanguage}
            value={locale}
            className="rounded-md border border-[#CBD5D0] bg-white px-2 py-2 text-sm text-[#26332F]"
          >
            {locales.map((locale) => (
              <option key={locale} value={locale}>
                {locale.toUpperCase()}
              </option>
            ))}
          </select>
          <Button
            className="min-h-10"
            onClick={() =>
              document
                .querySelector("#upload")
                ?.scrollIntoView({ behavior: "smooth" })
            }
          >
            {t("upload")}
          </Button>
        </div>
        <button
          type="button"
          className="grid size-11 place-items-center rounded-lg text-[#183D35] md:hidden"
          onClick={() => setOpen(!open)}
          aria-expanded={open}
          aria-controls="mobile-navigation"
        >
          {open ? <X /> : <Menu />}
          <span className="sr-only">
            {open ? t("closeMenu") : t("openMenu")}
          </span>
        </button>
      </nav>
      {open && (
        <div
          id="mobile-navigation"
          className="border-t border-[#E8ECE9] bg-white px-5 py-5 md:hidden"
        >
          <div className="flex flex-col gap-4">
            {links.map(([key, href]) => (
              <a
                key={key}
                href={href}
                onClick={() => setOpen(false)}
                className="font-medium text-[#26332F]"
              >
                {t(key)}
              </a>
            ))}
            <select
              onChange={changeLanguage}
              value={locale}
              className="rounded-md border border-[#CBD5D0] px-3 py-3"
              aria-label={t("language")}
            >
              {locales.map((locale) => (
                <option key={locale} value={locale}>
                  {locale.toUpperCase()}
                </option>
              ))}
            </select>
            <Button
              onClick={() => {
                setOpen(false);
                document
                  .querySelector("#upload")
                  ?.scrollIntoView({ behavior: "smooth" });
              }}
            >
              {t("upload")}
            </Button>
          </div>
        </div>
      )}
    </header>
  );
}
