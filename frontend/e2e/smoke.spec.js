import { test, expect } from 'playwright/test';

test('local application renders the scanner shell', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByText('LLMGuard')).toBeVisible();
  await expect(page.getByRole('button', { name: /Prompt scanner/i })).toBeVisible();
  await page.screenshot({ path: '../docs/screenshots/phase17-dashboard.png', fullPage: true });
  await page.getByRole('button', { name: /Prompt scanner/i }).click();
  await expect(page.getByText('Inspect prompts before they reach your model.')).toBeVisible();
  await page.screenshot({ path: '../docs/screenshots/phase17-scanner.png', fullPage: true });
});

test('mobile layout keeps primary navigation accessible', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');
  await expect(page.getByText('LLMGuard')).toBeVisible();
  await expect(page.locator('body')).not.toHaveCSS('overflow-x', 'scroll');
});
