const fs = require("node:fs/promises");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");

const ROOT = "/Users/hinchamtsang/GPT Codex PAISHU HONE /pptx-restructure-work/final-visual-v3";
const HTML = path.join(ROOT, "html", "AI内容工厂产品介绍_完整产品介绍版_深澜智能.html");
const OUT = path.join(ROOT, "html-preview");
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

async function main() {
  await fs.rm(OUT, { recursive: true, force: true });
  await fs.mkdir(OUT, { recursive: true });
  const browser = await chromium.launch({
    headless: true,
    executablePath: CHROME,
    args: ["--disable-gpu", "--no-sandbox", "--hide-scrollbars"],
  });
  const page = await browser.newPage({ viewport: { width: 1400, height: 820 }, deviceScaleFactor: 1 });
  await page.goto(pathToFileURL(HTML).href, { waitUntil: "networkidle" });
  const count = await page.locator(".slide").count();
  for (let i = 0; i < count; i++) {
    const slide = page.locator(".slide").nth(i);
    await slide.scrollIntoViewIfNeeded();
    await slide.screenshot({ path: path.join(OUT, `html-slide-${String(i + 1).padStart(2, "0")}.png`) });
  }
  await browser.close();
  console.log(JSON.stringify({ html: HTML, output: OUT, count }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
