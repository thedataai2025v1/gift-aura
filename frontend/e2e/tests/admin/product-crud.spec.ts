import { expect, test } from "@playwright/test";

test("admin logs in, creates a product, and it appears on the storefront", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("admin@giftaura.in");
  await page.getByLabel("Password").fill("GiftAura@Admin123");
  await page.getByRole("button", { name: "Login" }).click();
  await expect(page).toHaveURL("http://localhost:5174/");
  await expect(page.getByText("Dashboard")).toBeVisible();

  const productName = "Playwright Test Gift";
  await page.goto("/products/new");
  await page.getByLabel("Name").fill(productName);
  await page.getByLabel("SKU").fill("SKU-PLAYWRIGHT-001");
  await page.getByLabel("Category").selectOption({ index: 1 });
  await page.getByLabel("Description").fill("Created by the Playwright E2E smoke suite.");
  await page.getByLabel("Price (₹)", { exact: true }).fill("499");
  await page.getByLabel("Stock quantity").fill("10");

  await page.getByRole("button", { name: "Save product" }).click();
  await expect(page).toHaveURL(/\/products\/[0-9a-f-]{36}$/);
  await expect(page.getByText("Edit product")).toBeVisible();

  // Verify it's live on the customer-facing storefront (cross-app check via the public API)
  const response = await page.request.get(
    `http://localhost:5173/api/v1/products?q=${encodeURIComponent(productName)}`,
  );
  expect(response.ok()).toBeTruthy();
  const body = await response.json();
  expect(body.items.some((p: { name: string }) => p.name === productName)).toBeTruthy();
});
