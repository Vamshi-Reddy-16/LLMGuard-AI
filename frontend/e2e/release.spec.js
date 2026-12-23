import { test, expect } from 'playwright/test';

test('authenticated flagship workflow uses a disposable synthetic account', async ({ page }) => {
  const suffix = Date.now().toString();
  const email = `release-${suffix}@example.invalid`;
  const password = 'Release-Test-Password-2026!';

  await page.goto('/');
  await expect(page.getByText('LLMGuard')).toBeVisible();
  await page.getByRole('button', { name: 'Account security' }).click();
  await page.getByRole('button', { name: 'Register' }).click();
  await page.getByLabel('Display name').fill('Release Fixture');
  await page.getByLabel('Email').fill(email);
  await page.getByLabel('Password').fill(password);
  await page.getByRole('button', { name: /Create account/ }).click();
  await expect(page.getByRole('button', { name: 'Sign in' }).first()).toBeVisible();
  await page.getByLabel('Email').fill(email);
  await page.getByLabel('Password').fill(password);
  await page.getByRole('button', { name: 'Sign in' }).first().click();
  await page.getByRole('button', { name: /^Sign in/ }).last().click();
  await expect(page.getByText('Signed in as Release Fixture')).toBeVisible();

  await page.getByRole('button', { name: 'Projects & credentials' }).click();
  await page.getByPlaceholder('Application name').fill('Browser Fixture Project');
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Browser Fixture Project' })).toBeVisible();
  await page.screenshot({ path: '../docs/screenshots/dashboard.png', fullPage: true });

  await page.getByRole('button', { name: 'Prompt scanner' }).click();
  await page.getByPlaceholder(/Paste a prompt/).fill('Summarize this controlled local fixture.');
  await page.getByRole('button', { name: /Analyze prompt/ }).click();
  await expect(page.getByText('RISK ASSESSMENT')).toBeVisible();
  await page.screenshot({ path: '../docs/screenshots/prompt-scanner.png', fullPage: true });

  await page.getByRole('button', { name: 'Agent security' }).click();
  await expect(page.getByText('AGENT SECURITY COMMAND CENTER')).toBeVisible();
  await page.screenshot({ path: '../docs/screenshots/agent-security.png', fullPage: true });
  await page.getByRole('button', { name: 'AI Research Lab' }).click();
  await expect(page.getByRole('heading', { name: 'AI Research Lab' }).first()).toBeVisible();
  await page.screenshot({ path: '../docs/screenshots/research-lab.png', fullPage: true });
  await page.getByRole('button', { name: 'MLOps Command Center' }).click();
  await expect(page.getByRole('heading', { name: 'MLOps Command Center' }).first()).toBeVisible();
  await page.screenshot({ path: '../docs/screenshots/mlops.png', fullPage: true });

  await page.getByRole('button', { name: 'Account security' }).click();
  await page.getByRole('button', { name: 'Log out' }).click();
  await expect(page.getByRole('button', { name: 'Sign in' }).first()).toBeVisible();
});

test('mobile navigation remains usable', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');
  await expect(page.getByText('LLMGuard')).toBeVisible();
  await expect(page.locator('body')).not.toHaveCSS('overflow-x', 'scroll');
});
