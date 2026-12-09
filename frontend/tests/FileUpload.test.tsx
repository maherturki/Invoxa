import { fireEvent, render, screen } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { describe, expect, it, vi } from "vitest";
import { FileUpload } from "@/components/upload/FileUpload";
import messages from "@/messages/en.json";

function renderUpload(props: Partial<React.ComponentProps<typeof FileUpload>> = {}) {
  return render(
    <NextIntlClientProvider locale="en" messages={messages}>
      <FileUpload
        file={null}
        onFileChange={vi.fn()}
        onConvert={vi.fn()}
        onCancel={vi.fn()}
        busy={false}
        progress={null}
        {...props}
      />
    </NextIntlClientProvider>,
  );
}

describe("FileUpload", () => {
  it("rejects unsupported file types", () => {
    renderUpload();
    const input = document.querySelector('input[type="file"]') as HTMLInputElement;
    fireEvent.change(input, { target: { files: [new File(["text"], "invoice.txt", { type: "text/plain" })] } });
    expect(screen.getByRole("alert")).toHaveTextContent("Unsupported file type.");
  });

  it("shows selected file details and remove action", () => {
    const file = new File(["<Invoice />"], "invoice.xml", { type: "application/xml" });
    const onFileChange = vi.fn();
    renderUpload({ file, onFileChange });
    expect(screen.getByText("invoice.xml")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Remove" }));
    expect(onFileChange).toHaveBeenCalledWith(null);
  });
});
