import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("/Users/hinchamtsang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright");
const { PDFDocument } = require("/Users/hinchamtsang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/pdf-lib");

const suiteRoot = path.resolve(import.meta.dirname, "..");
const chromePath = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const report = {
  ok: true,
  browser: "Google Chrome headless via bundled Playwright",
  pages: {},
  interactionChecks: {},
  printCheck: {},
  findings: [],
};

function fail(scope, message) {
  report.ok = false;
  report.findings.push({ severity: "error", scope, message });
}

function fileUrl(name) {
  return pathToFileURL(path.join(suiteRoot, name)).href;
}

async function inspectPage(browser, name, viewport, screenshotName, fullPage = true) {
  const context = await browser.newContext({ viewport, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const consoleIssues = [];
  const pageErrors = [];
  const externalRequests = [];

  page.on("console", (message) => {
    if (message.type() === "error" || message.type() === "warning") {
      consoleIssues.push({ type: message.type(), text: message.text() });
    }
  });
  page.on("pageerror", (error) => pageErrors.push(error.message));
  page.on("request", (request) => {
    const url = request.url();
    if (!url.startsWith("file:") && !url.startsWith("data:") && !url.startsWith("blob:")) {
      externalRequests.push(url);
    }
  });

  await page.goto(fileUrl(name), { waitUntil: "load" });
  await page.waitForTimeout(120);

  const diagnostics = await page.evaluate(() => {
    const interactive = Array.from(document.querySelectorAll("button, a, input, select, textarea"));
    const unnamed = interactive.filter((node) => {
      const aria = node.getAttribute("aria-label") || node.getAttribute("aria-labelledby");
      const text = (node.textContent || "").trim();
      const title = node.getAttribute("title");
      const value = node instanceof HTMLInputElement ? node.placeholder || node.value : "";
      const hasAssociatedLabel = "labels" in node && node.labels && node.labels.length > 0;
      return !aria && !text && !title && !value && !hasAssociatedLabel;
    }).length;
    return {
      title: document.title,
      h1Count: document.querySelectorAll("h1").length,
      unnamedInteractive: unnamed,
      horizontalOverflow: Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth),
      bodyHeight: document.body.scrollHeight,
      bodyWidth: document.body.scrollWidth,
    };
  });

  await page.screenshot({ path: path.join(import.meta.dirname, screenshotName), fullPage });

  const pageReport = {
    viewport,
    ...diagnostics,
    consoleIssues,
    pageErrors,
    externalRequests,
  };
  report.pages[`${name}@${viewport.width}x${viewport.height}`] = pageReport;

  if (diagnostics.h1Count !== 1) fail(name, `expected one h1, found ${diagnostics.h1Count}`);
  if (diagnostics.unnamedInteractive !== 0) fail(name, `${diagnostics.unnamedInteractive} interactive controls have no accessible name`);
  if (diagnostics.horizontalOverflow > 2) fail(name, `horizontal overflow is ${diagnostics.horizontalOverflow}px at ${viewport.width}px`);
  if (consoleIssues.length) fail(name, `console issues: ${JSON.stringify(consoleIssues)}`);
  if (pageErrors.length) fail(name, `page errors: ${JSON.stringify(pageErrors)}`);
  if (externalRequests.length) fail(name, `external requests: ${JSON.stringify(externalRequests)}`);

  return { context, page };
}

const browser = await chromium.launch({
  headless: true,
  executablePath: chromePath,
  args: ["--no-sandbox", "--disable-gpu", "--hide-scrollbars"],
});

try {
  const desktop = { width: 1440, height: 1000 };
  const mobile = { width: 390, height: 844 };

  for (const [name, shot] of [
    ["index.html", "index-desktop.png"],
    ["01-agent-skills-overview.html", "a-overview-desktop.png"],
    ["03-agent-skills-dashboard.html", "c-dashboard-desktop.png"],
  ]) {
    const { context } = await inspectPage(browser, name, desktop, shot, true);
    await context.close();
  }

  {
    const { context } = await inspectPage(
      browser,
      "02-agent-skills-poster.html",
      { width: 1680, height: 1188 },
      "b-poster-desktop.png",
      true,
    );
    await context.close();
  }

  for (const [name, shot] of [
    ["index.html", "index-mobile.png"],
    ["01-agent-skills-overview.html", "a-overview-mobile.png"],
    ["02-agent-skills-poster.html", "b-poster-mobile.png"],
    ["03-agent-skills-dashboard.html", "c-dashboard-mobile.png"],
  ]) {
    const { context } = await inspectPage(browser, name, mobile, shot, false);
    await context.close();
  }

  {
    const context = await browser.newContext({ viewport: desktop });
    const page = await context.newPage();
    await page.goto(fileUrl("01-agent-skills-overview.html"), { waitUntil: "load" });
    const cards = page.locator("button.adapter-card");
    const count = await cards.count();
    if (count !== 11) fail("A interactions", `expected 11 cards, found ${count}`);

    const first = cards.first();
    await first.focus();
    await first.press("Enter");
    const openedByKeyboard = await page.locator("#detailDialog").evaluate((dialog) => dialog.open);
    const detailLists = await page.locator("#dialogBody li").count();
    await page.locator("#dialogClose").click();
    const focusRestored = await first.evaluate((node) => document.activeElement === node);
    await first.click();
    await page.keyboard.press("Escape");
    const closedByEscape = !(await page.locator("#detailDialog").evaluate((dialog) => dialog.open));
    report.interactionChecks.A = { count, openedByKeyboard, detailLists, focusRestored, closedByEscape };
    if (!openedByKeyboard || !focusRestored || !closedByEscape || detailLists < 15) {
      fail("A interactions", JSON.stringify(report.interactionChecks.A));
    }
    await context.close();
  }

  {
    const context = await browser.newContext({ viewport: desktop });
    const page = await context.newPage();
    await page.goto(fileUrl("03-agent-skills-dashboard.html"), { waitUntil: "load" });
    const initial = await page.locator("article.adapter-card").count();
    await page.locator("#search").fill("mimo-v2-5-tts");
    const exactSearch = await page.locator("article.adapter-card").count();
    await page.locator("#reset").click();
    const afterReset = await page.locator("article.adapter-card").count();
    await page.locator("#vendor-filter").selectOption({ label: "腾讯云" });
    const vendorFiltered = await page.locator("article.adapter-card").count();
    await page.locator("#reset").click();
    await page.locator("#search").fill("__no_such_agent__");
    const emptyVisible = await page.locator("#empty-state").isVisible();
    await page.locator("#empty-reset").click();

    const firstButton = page.locator(".detail-button").first();
    await firstButton.click();
    const drawerOpen = await page.locator("#drawer").evaluate((dialog) => dialog.open);
    const drawerSections = await page.locator("#drawer-body .detail-section").count();
    await page.keyboard.press("Escape");
    const drawerClosed = !(await page.locator("#drawer").evaluate((dialog) => dialog.open));
    const drawerFocusRestored = await firstButton.evaluate((node) => document.activeElement === node);

    report.interactionChecks.C = {
      initial,
      exactSearch,
      afterReset,
      vendorFiltered,
      emptyVisible,
      drawerOpen,
      drawerSections,
      drawerClosed,
      drawerFocusRestored,
    };
    if (
      initial !== 11 || exactSearch !== 1 || afterReset !== 11 || vendorFiltered !== 1 ||
      !emptyVisible || !drawerOpen || drawerSections !== 5 || !drawerClosed || !drawerFocusRestored
    ) {
      fail("C interactions", JSON.stringify(report.interactionChecks.C));
    }
    await context.close();
  }

  {
    const context = await browser.newContext({ viewport: { width: 1680, height: 1188 } });
    const page = await context.newPage();
    await page.goto(fileUrl("02-agent-skills-poster.html"), { waitUntil: "load" });
    await page.emulateMedia({ media: "print" });
    const pdfPath = path.join(import.meta.dirname, "b-poster-print-check.pdf");
    await page.pdf({
      path: pdfPath,
      printBackground: true,
      preferCSSPageSize: true,
      margin: { top: "0", right: "0", bottom: "0", left: "0" },
    });
    const pdf = await PDFDocument.load(fs.readFileSync(pdfPath));
    const pageCount = pdf.getPageCount();
    const adapters = await page.locator(".adapter-card").count();
    const owners = await page.locator(".owner-band").count();
    report.printCheck = { pageCount, adapters, owners, pdf: path.basename(pdfPath) };
    if (pageCount !== 1 || adapters !== 11 || owners !== 5) fail("B print", JSON.stringify(report.printCheck));
    await context.close();
  }
} finally {
  await browser.close();
}

fs.writeFileSync(path.join(import.meta.dirname, "browser-report.json"), `${JSON.stringify(report, null, 2)}\n`);
console.log(JSON.stringify(report, null, 2));
process.exitCode = report.ok ? 0 : 1;
