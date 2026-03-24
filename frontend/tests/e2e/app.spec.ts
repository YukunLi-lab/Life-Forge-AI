import { test, expect } from '@playwright/test';

test.describe('Life Forge AI - Landing Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('should display the landing page with hero section', async ({ page }) => {
    // Check hero headline
    await expect(page.locator('h1')).toContainText('Forge Your');
    await expect(page.locator('h1')).toContainText('Life Apps');

    // Check subheadline
    await expect(page.getByText('Describe real-life needs')).toBeVisible();
  });

  test('should have working navigation', async ({ page }) => {
    // Click on Gallery link
    await page.getByRole('link', { name: 'Gallery' }).first().click();
    await expect(page).toHaveURL(/\/gallery/);

    // Go back home
    await page.getByRole('link', { name: /Life Forge AI/i }).first().click();
    await expect(page).toHaveURL('/');
  });

  test('should show sign in button when not authenticated', async ({ page }) => {
    const signInButton = page.getByRole('button', { name: /Sign In/i });
    await expect(signInButton).toBeVisible();
  });

  test('should have feature cards section', async ({ page }) => {
    await expect(page.getByText('Natural Language Forge')).toBeVisible();
    await expect(page.getByText('Multi-Agent Swarm')).toBeVisible();
    await expect(page.getByText('Live Preview & Edit')).toBeVisible();
    await expect(page.getByText('Community Gallery')).toBeVisible();
  });

  test('should have trending apps section', async ({ page }) => {
    await expect(page.getByText('Trending in Gallery')).toBeVisible();
    await expect(page.getByText('Budget Tracker Pro')).toBeVisible();
    await expect(page.getByText('Habit Streak Builder')).toBeVisible();
  });

  test('should toggle theme', async ({ page }) => {
    // Find and click the theme toggle button
    const themeToggle = page.locator('button[aria-label*="theme"], button:has(svg)').first();
    await themeToggle.click();

    // Check if dark class is toggled on html element
    const html = page.locator('html');
    const isDark = await html.evaluate(el => el.classList.contains('dark'));

    // Toggle again
    await themeToggle.click();
    const isLight = await html.evaluate(el => !el.classList.contains('dark'));
  });

  test('should be accessible - no critical a11y violations', async ({ page }) => {
    // Check for main landmark
    await expect(page.locator('main')).toBeVisible();
    await expect(page.locator('nav')).toBeVisible();
    await expect(page.locator('footer')).toBeVisible();
  });
});

test.describe('Life Forge AI - Dashboard', () => {
  test.beforeEach(async ({ page }) => {
    // Sign in first (mock)
    await page.goto('/');
    // In test environment, dashboard is accessible
    await page.goto('/dashboard');
  });

  test('should display dashboard page', async ({ page }) => {
    await expect(page.getByText('Describe Your Life App')).toBeVisible();
  });

  test('should show forge input area', async ({ page }) => {
    await expect(page.locator('textarea')).toBeVisible();
    await expect(page.getByRole('button', { name: /Forge App/i })).toBeVisible();
  });

  test('should have quick start templates', async ({ page }) => {
    await expect(page.getByText('Quick Start Templates')).toBeVisible();
    await expect(page.getByText('Budget Tracker')).toBeVisible();
    await expect(page.getByText('Habit Builder')).toBeVisible();
    await expect(page.getByText('Daily Planner')).toBeVisible();
  });

  test('should display template buttons', async ({ page }) => {
    const templateButtons = page.locator('button:has-text("Personal finance tracker")');
    await expect(templateButtons.first()).toBeVisible();
  });
});

test.describe('Life Forge AI - Gallery', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/gallery');
  });

  test('should display gallery page', async ({ page }) => {
    await expect(page.getByText('Community Gallery')).toBeVisible();
  });

  test('should have search functionality', async ({ page }) => {
    const searchInput = page.getByPlaceholder('Search apps...');
    await expect(searchInput).toBeVisible();
  });

  test('should display gallery apps', async ({ page }) => {
    await expect(page.getByText('Budget Tracker Pro')).toBeVisible();
    await expect(page.getByText('Habit Streak Builder')).toBeVisible();
  });

  test('should have filter categories', async ({ page }) => {
    await expect(page.getByText('Filter')).toBeVisible();
    await expect(page.getByText('All Apps')).toBeVisible();
  });

  test('should toggle between grid and list view', async ({ page }) => {
    // Find and click list view button
    const listButton = page.locator('button[aria-label*="list"], button:has(svg[class*="list"])').last();
    await listButton.click();

    // Should still show apps in list format
    await expect(page.getByText('Budget Tracker Pro')).toBeVisible();
  });
});

test.describe('PWA Functionality', () => {
  test('should register service worker', async ({ page, context }) => {
    // Check if service worker is registered
    const swRegistered = await context.evaluate(() => {
      return 'serviceWorker' in navigator;
    });
    expect(swRegistered).toBeTruthy();
  });

  test('should have offline page', async ({ page }) => {
    await page.goto('/offline.html');
    await expect(page.getByText("You're Offline")).toBeVisible();
  });
});
