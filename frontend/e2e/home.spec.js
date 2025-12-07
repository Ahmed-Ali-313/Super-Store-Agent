import { test, expect } from '@playwright/test';

test.describe('Home Page Navigation', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the base URL (Home Page) before each test
    await page.goto('/');
  });

  test('should navigate to Customer Chat page', async ({ page }) => {
    await expect(page.getByText('Welcome to the Superstore Agent!')).toBeVisible();
    await page.getByRole('button', { name: 'Customer' }).click();
    await expect(page.getByText('Customer Chat')).toBeVisible();
    await expect(page.url()).toContain('/customer');
  });

  test('should navigate to Admin Chat page', async ({ page }) => {
    await expect(page.getByText('Welcome to the Superstore Agent!')).toBeVisible();
    await page.getByRole('button', { name: 'Admin' }).click();
    await expect(page.getByText('Admin Chat')).toBeVisible();
    await expect(page.url()).toContain('/admin');
  });
});
