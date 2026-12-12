import { expect, test } from "@playwright/test";
import path from "node:path";

test("valid invoice workflow reports parsing and validation separately", async ({
  page,
}) => {
  await page.goto("/en");
  const fileChooserPromise =
    page.waitForEvent("filechooser");
  await page.getByRole("button", { name: "Browse files" }).click();
  const fileChooser = await fileChooserPromise;
  await fileChooser.setFiles(
    path.resolve(
      "../backend/tests/fixtures/official/ubl/en16931-ubl-example1.xml",
    ),
  );
  await expect(
    page.getByText("en16931-ubl-example1.xml"),
  ).toBeVisible();

  await page.getByRole("button", { name: "Convert invoice" }).click();
  await expect(page.getByText("Processing and container stages")).toBeVisible({
    timeout: 30_000,
  });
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
