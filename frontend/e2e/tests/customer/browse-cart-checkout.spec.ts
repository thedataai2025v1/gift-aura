import { expect, test } from "@playwright/test";

test("browse a category, add to cart, and check out with COD", async ({ page }) => {
  // Register a fresh customer
  await page.goto("/register");
  await page.getByLabel("Full name").fill("Playwright Shopper");
  await page.getByLabel("Email").fill("playwright-shopper@example.com");
  await page.getByLabel("Password").fill("supersecret1");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page).toHaveURL("/");

  // Browse the Birthday gifts category and add the first product to cart
  await page.goto("/category/birthday-gifts");
  await expect(page.getByText(/products?\)?$/i).first()).toBeVisible();
  await page.getByRole("button", { name: "Add to cart" }).first().click();

  // Go to cart, confirm an item is there, proceed to checkout
  await page.goto("/cart");
  await expect(page.getByText("Your cart (1)")).toBeVisible();
  await page.getByRole("button", { name: "Proceed to checkout" }).click();
  await expect(page).toHaveURL("/checkout");

  // Fill in a delivery address
  await page.getByPlaceholder("Rahul").fill("Play");
  await page.getByPlaceholder("Sharma").fill("Wright");
  await page.getByPlaceholder("+91 98765 43210").fill("+919876500001");
  await page.getByPlaceholder("Flat / House no, Street").fill("221B Baker Street");
  await page.getByPlaceholder("Nellore").fill("Nellore");
  await page.getByPlaceholder("524002").fill("524002");
  await page.getByPlaceholder("Andhra Pradesh").fill("Andhra Pradesh");
  await page.getByRole("button", { name: "Save address" }).click();

  // Select Cash on delivery and place the order
  await page.getByRole("button", { name: "Cash on delivery" }).click();
  await page.getByRole("button", { name: /Place order/ }).click();

  // Confirmation page shows the order number
  await expect(page).toHaveURL(/\/order-confirmation\//);
  await expect(page.getByText("Order placed!")).toBeVisible();
});
