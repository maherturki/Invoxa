import type { ReactNode } from "react";

export function StatusBadge({
  children,
  tone = "neutral",
}: {
  children: ReactNode;
  tone?: "neutral" | "success" | "warning" | "error";
}) {
  const tones = {
    neutral: "border-[#D9E0DC] bg-[#F7F8F6] text-[#52615B]",
    success: "border-[#BFD8CC] bg-[#EFF7F2] text-[#21845A]",
    warning: "border-[#E6CC8A] bg-[#FFF8E7] text-[#7A5B12]",
    error: "border-[#E6B8B8] bg-[#FFF2F2] text-[#A52A2A]",
  };
  return (
    <span
      className={`inline-flex rounded-full border px-3 py-1 text-xs font-semibold ${tones[tone]}`}
    >
      {children}
    </span>
  );
}
