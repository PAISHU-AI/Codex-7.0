import fs from "node:fs";
import path from "node:path";

const root = path.resolve(import.meta.dirname, "..");
const agentPages = [
  "01-agent-skills-overview.html",
  "02-agent-skills-poster.html",
  "03-agent-skills-dashboard.html",
];
const allPages = ["index.html", ...agentPages];
const expectedIds = [
  "aenvironment-operator",
  "agently-mail",
  "alibabacloud-platform-operator",
  "coze-operator",
  "dingtalk-workspace",
  "huawei-agentarts-operator",
  "mimo-v2-5-tts",
  "tencent-cloudbase-operator",
  "volcengine-agentkit",
  "workctl",
  "youdaonote-operator",
];

const findings = [];
const add = (severity, file, message) => findings.push({ severity, file, message });

for (const file of allPages) {
  const fullPath = path.join(root, file);
  if (!fs.existsSync(fullPath)) {
    add("error", file, "file missing");
    continue;
  }
  const html = fs.readFileSync(fullPath, "utf8");
  if (!/^\s*<!doctype html>/i.test(html)) add("error", file, "missing HTML5 doctype");
  if (!/<html\s+[^>]*lang=["']zh-CN["']/i.test(html)) add("error", file, "missing zh-CN language declaration");
  if (!/<title>[^<]+<\/title>/i.test(html)) add("error", file, "missing non-empty title");
  if (!/Copyright © 2026 by PAISHU\. All rights reserved\./.test(html)) add("error", file, "missing PAISHU copyright");
  if (/(?:src|href)\s*=\s*["']https?:\/\//i.test(html)) add("error", file, "external src/href dependency found");
  if (/\b(?:TODO|TBD)\b/.test(html)) add("error", file, "placeholder marker found");
}

for (const file of agentPages) {
  const fullPath = path.join(root, file);
  if (!fs.existsSync(fullPath)) continue;
  const html = fs.readFileSync(fullPath, "utf8");
  for (const id of expectedIds) {
    if (!html.includes(id)) add("error", file, `missing adapter id: ${id}`);
  }
}

const index = fs.existsSync(path.join(root, "index.html"))
  ? fs.readFileSync(path.join(root, "index.html"), "utf8")
  : "";
for (const file of agentPages) {
  if (!index.includes(`href="${file}"`)) add("error", "index.html", `missing local link: ${file}`);
}

const report = {
  ok: findings.every((item) => item.severity !== "error"),
  checkedPages: allPages.length,
  expectedAdaptersPerView: expectedIds.length,
  findings,
};

fs.writeFileSync(path.join(import.meta.dirname, "structural-report.json"), `${JSON.stringify(report, null, 2)}\n`);
console.log(JSON.stringify(report, null, 2));
process.exitCode = report.ok ? 0 : 1;

