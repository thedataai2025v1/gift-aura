import { expect, test } from "@playwright/test";

test("login and add a product to the wishlist", async ({ page }) => {
  await page.goto("/register");
  await page.getByLabel("Full name").fill("Playwright Wisher");
  await page.getByLabel("Email").fill("playwright-wisher@example.com");
  await page.getByLabel("Password").fill("supersecret1");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page).toHaveURL("/");

  await page.goto("/category/birthday-gifts");
  await page.locator('a[href^="/product/"]').first().click();
  await expect(page.getByRole("button", { name: "Add to wishlist" })).toBeVisible();
  await page.getByRole("button", { name: "Add to wishlist" }).click();
  await expect(page.getByRole("button", { name: "In wishlist ✓" })).toBeVisible();

  await page.goto("/wishlist");
  await expect(page.getByText("My wishlist")).toBeVisible();
  await expect(page.locator("text=Remove").first()).toBeVisible();
});
