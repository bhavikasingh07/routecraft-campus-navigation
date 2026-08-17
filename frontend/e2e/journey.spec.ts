import { test, expect } from "@playwright/test";

/**
 * Covers the full RouteCraft user journey end to end against a real running
 * backend + seeded database:
 * Login -> Dashboard -> search a destination -> get a shortest route on the
 * map -> book a classroom -> register for an event -> report a lost item ->
 * ask the AI assistant a question.
 *
 * Requires the backend (port 8000) running against the seeded dev database,
 * and the frontend dev server (started automatically via webServer config).
 */

test.setTimeout(90_000);

test("full student journey", async ({ page }) => {
  // --- Login ---
  await page.goto("/login");
  await page.getByLabel(/email/i).fill("student@routecraft.edu");
  await page.getByLabel(/password/i).fill("student123");
  await page.getByRole("button", { name: /sign in/i }).click();

  await expect(page).toHaveURL(/\/dashboard/, { timeout: 15_000 });
  await expect(
    page.getByRole("heading", { name: /good (morning|afternoon|evening)/i }),
  ).toBeVisible();

  // --- Dashboard shows real seeded data ---
  await expect(page.getByText("Buildings on campus")).toBeVisible();

  const sidebar = page.getByRole("complementary");

  // --- Navigate to the map and search a destination ---
  await sidebar.getByRole("link", { name: "Campus Map" }).click();
  await expect(page).toHaveURL(/\/map/);
  await expect(page.getByPlaceholder("Search buildings...")).toBeVisible({ timeout: 15_000 });

  await page.getByPlaceholder("Search buildings...").fill("Sports Complex");
  await expect(page.getByText("Sports Complex", { exact: true })).toBeVisible();

  // --- Get a shortest route between two buildings ---
  const fromSelect = page.getByText("From...").first();
  await fromSelect.click();
  await page.getByRole("option", { name: "Main Library" }).click();

  const toSelect = page.getByText("To...").first();
  await toSelect.click();
  await page.getByRole("option", { name: "Sports Complex" }).click();

  await expect(page.getByText(/min walk/i)).toBeVisible({ timeout: 15_000 });

  // --- Book a classroom ---
  await sidebar.getByRole("link", { name: "Bookings" }).click();
  await expect(page).toHaveURL(/\/bookings/);
  await expect(page.getByText("E-101").first()).toBeVisible({ timeout: 15_000 });

  await page.locator("button", { hasText: "E-101" }).first().click();
  await expect(page.getByText("Book this room")).toBeVisible();

  const future = new Date();
  // Randomized offset so repeated runs don't collide with a booking a prior
  // run already confirmed for the exact same slot.
  future.setDate(future.getDate() + 20 + Math.floor(Math.random() * 200));
  future.setHours(14, 0, 0, 0);
  const startValue = future.toISOString().slice(0, 16);
  future.setHours(15, 0, 0, 0);
  const endValue = future.toISOString().slice(0, 16);

  const [startInput, endInput] = await page.locator('input[type="datetime-local"]').all();
  await startInput.fill(startValue);
  await endInput.fill(endValue);
  await page.getByRole("button", { name: /confirm booking/i }).click();
  await expect(page.getByText(/room booked/i)).toBeVisible({ timeout: 10_000 });

  // --- Register for an event ---
  await sidebar.getByRole("link", { name: "Events" }).click();
  await expect(page).toHaveURL(/\/events/);
  const eventCard = page.locator("div", { hasText: "Hack Night: Campus Systems" }).first();
  await expect(eventCard).toBeVisible({ timeout: 15_000 });
  const registerButton = eventCard.getByRole("button", { name: /register|cancel/i }).first();
  const label = await registerButton.textContent();
  if (label?.trim() === "Register") {
    await registerButton.click();
    await expect(page.getByText(/you're registered/i)).toBeVisible({ timeout: 10_000 });
  }

  // --- Report a lost item ---
  await sidebar.getByRole("link", { name: "Lost & Found" }).click();
  await expect(page).toHaveURL(/\/lost-found/);
  await page.getByRole("button", { name: /report item/i }).click();
  await page.getByLabel("Title").fill("E2E Test Umbrella");
  await page.getByRole("button", { name: /submit report/i }).click();
  await expect(page.getByText(/report submitted/i)).toBeVisible({ timeout: 10_000 });

  // --- Ask the AI assistant a question ---
  await sidebar.getByRole("link", { name: "Assistant" }).click();
  await expect(page).toHaveURL(/\/assistant/);
  await page.getByText("What events are happening this week?").click();

  // Either a real streamed model answer or the graceful Ollama-unavailable
  // fallback — both prove the request/response loop works end to end.
  await expect(page.locator(".bg-muted").last()).not.toHaveText("", { timeout: 30_000 });
});
