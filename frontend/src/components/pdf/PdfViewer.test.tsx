import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { PdfViewer } from "./PdfViewer";

vi.mock("next-intl", () => ({
  useTranslations: (namespace: string) => (key: string) =>
    `${namespace}.${key}`,
}));

describe("PdfViewer", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("uses the same temporary PDF URL for preview and download and revokes it", () => {
    const createUrl = vi
      .spyOn(URL, "createObjectURL")
      .mockReturnValueOnce("blob:invoice")
      .mockReturnValueOnce("blob:updated");
    const revokeUrl = vi.spyOn(URL, "revokeObjectURL");
    const onDownload = vi.fn();
    const blob = new Blob(["%PDF-1.7"]);
    const { container, rerender, unmount } = render(
      <PdfViewer
        blob={blob}
        fileName="invoice.pdf"
        onDownload={onDownload}
        onRegenerate={vi.fn()}
        onBack={vi.fn()}
        isLoading={false}
        error=""
      />,
    );

    expect(createUrl).toHaveBeenCalledWith(blob);
    expect(container.querySelector("object")).toHaveAttribute(
      "data",
      "blob:invoice",
    );

    const updatedBlob = new Blob(["%PDF-1.7 updated"]);
    rerender(
      <PdfViewer
        blob={updatedBlob}
        fileName="invoice.pdf"
        onDownload={onDownload}
        onRegenerate={vi.fn()}
        onBack={vi.fn()}
        isLoading={false}
        error=""
      />,
    );
    expect(revokeUrl).toHaveBeenCalledWith("blob:invoice");
    expect(container.querySelector("object")).toHaveAttribute(
      "data",
      "blob:updated",
    );
    fireEvent.click(screen.getByRole("button", { name: "workflow.download" }));
    expect(onDownload).toHaveBeenCalledWith("blob:updated");
    unmount();
    expect(revokeUrl).toHaveBeenCalledWith("blob:updated");
  });

  it("shows a retry action when PDF generation fails", () => {
    const retry = vi.fn();
    render(
      <PdfViewer
        blob={null}
        fileName=""
        onDownload={vi.fn()}
        onRegenerate={retry}
        onBack={vi.fn()}
        isLoading={false}
        error="PDF rendering timed out."
      />,
    );

    expect(screen.getByRole("alert")).toHaveTextContent(
      "PDF rendering timed out.",
    );
    fireEvent.click(
      screen.getByRole("button", { name: "workflow.regenerate" }),
    );
    expect(retry).toHaveBeenCalledOnce();
  });
});
