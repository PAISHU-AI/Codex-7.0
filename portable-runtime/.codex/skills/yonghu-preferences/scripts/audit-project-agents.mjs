#!/usr/bin/env node

import fs from "node:fs";
import path from "node:path";
import { inspectV7Prompts } from "./v7-validator-contract.mjs";

const args = process.argv.slice(2);

function arg(name, fallback = "") {
  const index = args.indexOf(`--${name}`);
  return index >= 0 ? args[index + 1] || fallback : fallback;
}

const markers = [
  ".ai_project.md",
  "AGENTS.md",
  "docs",
  ".git",
  "package.json",
  "pnpm-workspace.yaml",
  "Cargo.toml",
  "pyproject.toml",
  "go.mod",
  "tauri.conf.json",
  "src-tauri"
];

function discoverProjectRoot(start) {
  let current = path.resolve(start);
  while (true) {
    for (const marker of markers) {
      if (fs.existsSync(path.join(current, marker))) return { projectRoot: current, marker };
    }
    const parent = path.dirname(current);
    if (parent === current) return { projectRoot: null, marker: null };
    current = parent;
  }
}

function readText(filePath) {
  return fs.existsSync(filePath) ? fs.readFileSync(filePath, "utf8") : "";
}

function lineCount(text) {
  return text.trimEnd().split(/\r?\n/).filter((line) => line.trim()).length;
}

function hasRel(root, rel) {
  return fs.existsSync(path.join(root, rel));
}

function isRuntimePromptArtifact(projectRoot, text) {
  const looksLikeSkillsWorkspace =
    hasRel(projectRoot, "skills/yonghu-preferences") &&
    hasRel(projectRoot, "prompts") &&
    (hasRel(projectRoot, "AGENTS5.3.md") || hasRel(projectRoot, "prompts/runtime-v5.2.md"));
  const looksLikeRuntimePrompt = /核心定位|每轮启动|Skills 调用|任务入口与路由专家刘亦菲|任务编排与交付专家彼得·德鲁克/.test(text);
  return looksLikeSkillsWorkspace && looksLikeRuntimePrompt;
}

function isPaishuRuntimeGovernanceWorkspace(projectRoot) {
  return (
    hasRel(projectRoot, "00_RUNTIME_GOVERNANCE/state/runtime-version.json") &&
    hasRel(projectRoot, "portable-runtime/MANIFEST.md") &&
    hasRel(projectRoot, "skill_system/codex")
  );
}

function auditPaishuRuntimeGovernanceAgents(projectRoot, text) {
  const contractPath = path.join(projectRoot, "00_RUNTIME_GOVERNANCE/state/runtime-version.json");
  let contract = {};
  let contractError = "";
  try {
    contract = JSON.parse(readText(contractPath));
  } catch (error) {
    contractError = String(error);
  }

  const active = contract.active_prompt_files || {};
  const runtimePromptPath = path.join(projectRoot, "skill_system/codex", active.runtime || "");
  const fullPromptPath = path.join(projectRoot, "skill_system/codex", active.full || "");
  const runtimePrompt = active.runtime ? readText(runtimePromptPath) : "";
  const fullPrompt = active.full ? readText(fullPromptPath) : "";
  const checks = {
    projectRulesTitle: text.includes("# Project AI Rules"),
    governanceMetadata:
      text.includes("Read When:") &&
      text.includes("Owner:") &&
      text.includes("Update Trigger:") &&
      text.includes("Validation:"),
    workspacePurpose: text.includes("## Workspace Purpose"),
    requiredReads: text.includes("## Required Reads"),
    runtimeAssetBoundary:
      text.includes("## Runtime Asset Rule") &&
      text.includes("portable-runtime/.codex/skills") &&
      text.includes("sole canonical skill authority"),
    postDeliveryBoundary: text.includes("## Post-Delivery Automation"),
    singleActiveRoute:
      (text.includes("All current assets have exactly one active route") ||
        text.includes("All current route-bearing Skill assets have exactly one active route")) &&
      text.includes("`PAISHU Source Route`"),
    currentOnlyLifecycle: text.includes("## Current-Only Lifecycle"),
    runtimeContract:
      !contractError &&
      contract.schema_version === 3 &&
      /^\d+\.\d+\.\d+$/.test(contract.runtime_version || "") &&
      /^\d+\.\d+$/.test(contract.compatibility_version || "") &&
      contract.portable_skill_authority === "portable-runtime/.codex/skills",
    activePromptFiles: Boolean(runtimePrompt && fullPrompt),
    runtimePriority: runtimePrompt.includes("## 1. 规则优先级"),
    activeHookBoundary:
      runtimePrompt.includes("主动治理钩子") &&
      fullPrompt.includes("主动治理钩子")
  };
  if (/^7\./.test(contract.runtime_version || "")) {
    Object.assign(checks, inspectV7Prompts(projectRoot, contract, runtimePrompt, fullPrompt));
  }
  const missing = Object.entries(checks)
    .filter(([, present]) => !present)
    .map(([name]) => name);
  const forbidden = forbiddenPatterns
    .filter((item) => ["secret-like-content", "raw-log-dump"].includes(item.name) && item.pattern.test(text))
    .map((item) => item.name);

  return {
    ok: missing.length === 0 && forbidden.length === 0,
    projectType: "paishu-runtime-governance",
    schema: "paishu-runtime-governance-v1",
    checks,
    missingRuntimeGovernanceChecks: missing,
    forbidden,
    warnings: contractError ? [`runtime-version contract is invalid: ${contractError}`] : []
  };
}

function allowsGlobalSkillsPath(text) {
  return (
    text.includes("<!-- ALLOW GLOBAL SKILLS PATH -->") ||
    text.includes("## Global Skills Path Exception")
  );
}

function hasProjectLocalYonghuPreferences(text) {
  return text.split(/\r?\n/).some((line) => {
    if (/user-skills[\\/]|routing-core\.md|memory-reliability-style\.md/i.test(line)) return true;
    if (!/(^|[\s`"'(])\.?[\\/]*skills[\\/]+yonghu-preferences/i.test(line)) return false;
    return !/(\$CODEX_HOME|%USERPROFILE%|\.codex[\\/]+skills|C:[\\/]+Users[\\/]+[^\\/]+[\\/]+\.codex)/i.test(line);
  });
}

const requiredSections = [
  "## Rule Scope",
  "## Context Entry Points",
  "## User Requirements",
  "## Working Rules",
  "## Safety And Confirmation Gates",
  "## Verification Gates",
  "## Project Memory Sync",
  "## Do Not Include / Do Not Do"
];

const forbiddenPatterns = [
  { name: "global-runtime-role-definitions", pattern: /任务入口与路由专家刘亦菲|任务编排与交付专家彼得·德鲁克|主执行角色|专业 skill|professional skills|skill-router-style/i },
  { name: "global-skills-path", pattern: /\$CODEX_HOME|%USERPROFILE%|\.codex[\\/]+skills|C:[\\/]+Users[\\/]+[^\\/]+[\\/]+\.codex/i },
  { name: "project-local-yonghu-preferences", pattern: /(skills[\\/]+yonghu-preferences|user-skills[\\/]|routing-core\.md|memory-reliability-style\.md)/i },
  { name: "runtime-prompt-sections", pattern: /##\s*0\.\s*核心定位|##\s*每轮启动|##\s*Skills 调用/i },
  { name: "secret-like-content", pattern: /(api[_-]?key|secret|token|password|credential)\s*[:=]\s*['"]?[A-Za-z0-9_\-]{12,}/i },
  { name: "raw-log-dump", pattern: /(stdout|stderr|stack trace|traceback|exception log).{0,40}(begin|dump|full)/i }
];

const discovered = discoverProjectRoot(arg("cwd", process.cwd()));
const projectless = !discovered.projectRoot;

if (projectless) {
  process.stdout.write(
    `${JSON.stringify(
      {
        ok: false,
        projectless: true,
        message: "No project root marker found.",
        startDir: path.resolve(arg("cwd", process.cwd()))
      },
      null,
      2
    )}\n`
  );
  process.exit(1);
}

const projectRoot = discovered.projectRoot;
const agentsPath = path.join(projectRoot, "AGENTS.md");
const text = readText(agentsPath);
const missing = [];
const warnings = [];
const forbidden = [];

if (!text) {
  process.stdout.write(
    `${JSON.stringify(
      {
        ok: false,
        projectless: false,
        projectRoot,
        projectMarker: discovered.marker,
        target: agentsPath,
        missing: ["AGENTS.md"],
        warnings,
        forbidden
      },
      null,
      2
    )}\n`
  );
  process.exit(1);
}

const runtimeArtifact = isRuntimePromptArtifact(projectRoot, text);

if (isPaishuRuntimeGovernanceWorkspace(projectRoot)) {
  const audit = auditPaishuRuntimeGovernanceAgents(projectRoot, text);
  process.stdout.write(
    `${JSON.stringify(
      {
        ...audit,
        skipped: false,
        runtimeArtifact: false,
        projectRoot,
        projectMarker: discovered.marker,
        target: agentsPath,
        lineCount: lineCount(text)
      },
      null,
      2
    )}\n`
  );
  process.exit(audit.ok ? 0 : 1);
}

if (runtimeArtifact) {
  process.stdout.write(
    `${JSON.stringify(
      {
        ok: true,
        skipped: true,
        runtimeArtifact: true,
        projectRoot,
        projectMarker: discovered.marker,
        target: agentsPath,
        lineCount: lineCount(text),
        warnings: [
          "AGENTS.md appears to be a runtime prompt artifact in a skills staging workspace, not a generated project rules file."
        ],
        forbidden: []
      },
      null,
      2
    )}\n`
  );
  process.exit(0);
}

for (const section of requiredSections) {
  if (!text.includes(section)) missing.push(section);
}

for (const item of forbiddenPatterns) {
  if (item.name === "global-skills-path" && allowsGlobalSkillsPath(text)) {
    if (item.pattern.test(text)) {
      warnings.push("Global skills path exception found; verify it is a short command pointer with project-local justification.");
    }
    continue;
  }
  if (item.name === "project-local-yonghu-preferences") {
    if (hasProjectLocalYonghuPreferences(text)) forbidden.push(item.name);
    continue;
  }
  if (item.pattern.test(text)) forbidden.push(item.name);
}

const lines = lineCount(text);
if (lines < 20) warnings.push("AGENTS.md is very short; verify required project-local rules are present.");
if (lines > 100) warnings.push("AGENTS.md exceeds the 100-line target; move structure, plans, and long docs into project memory.");
if (!text.includes("<!-- BEGIN MANAGED PROJECT AGENTS RULES -->")) {
  warnings.push("No managed project agents block found; refreshes may need diff review.");
}

const ok = missing.length === 0 && forbidden.length === 0 && lines <= 120;

process.stdout.write(
  `${JSON.stringify(
      {
        ok,
        projectType: "managed-project",
        schema: "managed-project-agents-v1",
        skipped: false,
      runtimeArtifact: false,
      projectRoot,
      projectMarker: discovered.marker,
      target: agentsPath,
      lineCount: lines,
      missingRequiredSections: missing,
      forbidden,
      warnings
    },
    null,
    2
  )}\n`
);

process.exit(ok ? 0 : 1);
