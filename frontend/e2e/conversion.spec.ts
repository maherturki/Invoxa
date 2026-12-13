import { expect, test } from "@playwright/test";
import path from "node:path";

test("valid invoice workflow reports parsing and validation separately", async ({
  page,
}) => {
  test.setTimeout(180_000);
  await page.goto("/en");
  await page.locator('input[type="file"]').setInputFiles(
    path.resolve(
      "../backend/tests/fixtures/official/ubl/en16931-ubl-example1.xml",
    ),
  );
  await expect(
    page.getByText("en16931-ubl-example1.xml"),
  ).toBeVisible();

  await page.getByRole("button", { name: "Convert invoice" }).click();
  await expect(page.getByText("XML parsed")).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Validation", exact: true }),
  ).toBeVisible();
  await expect(page.getByRole("button", { name: "Generate PDF" })).toBeVisible();
  await page.getByRole("button", { name: "Generate PDF" }).click();
  await expect(
    page.getByRole("heading", { name: "PDF preview", exact: true }),
  ).toBeVisible({ timeout: 30_000 });
  await expect(
    page.getByRole("button", { name: "Download PDF" }),
  ).toBeVisible();
});

test("malformed XML shows a parsing failure and no PDF action", async ({
  page,
}) => {
  await page.goto("/en");
  await page.locator('input[type="file"]').setInputFiles({
    name: "broken.xml",
    mimeType: "application/xml",
    buffer: Buffer.from("<Invoice>"),
  });
  await page.getByRole("button", { name: "Convert invoice" }).click();
  await expect(
    page.getByText(
      "The document is malformed or its embedded XML could not be read. Check the file and try again.",
    ),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Generate PDF" }),
  ).toHaveCount(0);
});

test("unsupported XML syntax shows an explicit unsupported-format error", async ({
  page,
}) => {
  await page.goto("/en");
  await page.locator('input[type="file"]').setInputFiles({
    name: "unknown.xml",
    mimeType: "application/xml",
    buffer: Buffer.from(
      '<?xml version="1.0"?><UnknownDocument><ID>UNKNOWN-1</ID></UnknownDocument>',
    ),
  });
  await page.getByRole("button", { name: "Convert invoice" }).click();
  await expect(
    page.getByText(
      "This invoice format or embedded XML attachment is not supported.",
    ),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Generate PDF" }),
  ).toHaveCount(0);
});
