#!/usr/bin/env node

import fs from "node:fs";
import path from "node:path";
import { inspectV7Bootstrap } from "./v7-validator-contract.mjs";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);

const args = new Set(process.argv.slice(2));
const repair = args.has("--repair") || args.has("-r");

function existingDir(...parts) {
  const candidate = path.join(...parts);
  return fs.existsSync(candidate) && fs.statSync(candidate).isDirectory()
    ? candidate
    : null;
}

function homeDir() {
  return process.env.HOME || process.env.USERPROFILE || "";
}

function resolveCodexHome() {
  if (process.env.CODEX_HOME && existingDir(process.env.CODEX_HOME)) {
    return path.resolve(process.env.CODEX_HOME);
  }
  const home = homeDir();
  const defaultHome = home ? existingDir(home, ".codex") : null;
  return defaultHome || path.join(home || process.cwd(), ".codex");
}

function filePurpose(filePath) {
  const text = fs.readFileSync(filePath, "utf8");
  const purpose = text.match(/## Purpose\s+([\s\S]*?)(?:\n## |\s*$)/);
  if (purpose) {
    const value = purpose[1].replace(/\s+/g, " ").trim();
    return value.length > 180 ? `${value.slice(0, 177)}...` : value;
  }
  const heading = text.match(/^#\s+(.+)$/m);
  return heading ? heading[1].trim() : "User routing and behavior rule.";
}

function readWhen(fileName) {
  const rules = {
    "routing-core.md": "Every turn after this index.",
    "communication-style.md": "Every turn before responding.",
    "memory-reliability-style.md": "When resolving global/project memory, project roots, or memory bootstrap repair.",
    "memory-stack-style.md": "Every non-trivial turn before project docs, knowledge graph, or professional skill reads.",
    "memory-evidence-style.md": "Before writing durable project memory, docs, debug reports, ADRs, roadmap items, or KG nodes/edges.",
    "global-memory-capture-style.md": "Every non-trivial turn before final response; always when user asks to remember or sets defaults.",
    "knowledge-graph-memory-style.md": "When project work may need relationship lookup, impact analysis, long-term continuity, or cross-layer memory.",
    "persona-style.md": "Every turn where tone/persona matters; always before emotionally sensitive replies.",
    "emotion-support-style.md": "When user sounds upset, tired, frustrated, discouraged, or asks for comfort/fun.",
    "user-profile-growth-style.md": "When user states stable preferences or repeated corrections.",
    "role-mesh-style.md": "Before multi-step, cross-domain, prompt/skill governance, Office / Creative content production, project-file edits, or high-risk tasks.",
    "role-host-style.md": "Before multi-step work, high-risk tasks, or final delivery checks.",
    "role-architect-style.md": "Before architecture, refactor, module split, tech selection, or major feature planning.",
    "role-coder-style.md": "Before writing or modifying code/config/tests.",
    "role-debugger-style.md": "Before debugging, fixing bugs, CI/build failures, regressions, or flaky tests.",
    "role-project-assistant-style.md": "Before/after project file changes, docs changes, or project memory audits.",
    "role-rule-governor-style.md": "Before modifying prompts, skills, user-skills, install docs, manifests, or distribution zips.",
    "role-information-expert-style.md": "Before research, current-fact verification, source comparison, citation-heavy work, or evidence synthesis.",
    "role-copywriting-expert-style.md": "Before writing, rewriting, polishing, packaging, or producing near-final written content.",
    "role-office-expert-style.md": "Before creating, editing, inspecting, converting, or packaging Office/PDF deliverables.",
    "role-product-expert-style.md": "Before product planning, PRD, workflow, scope, roadmap, or acceptance-criteria work.",
    "role-design-expert-style.md": "Before UI/UX design, redesign, visual polish, screenshots, or browser visual QA.",
    "role-security-expert-style.md": "Before security-sensitive work, secret handling, auth/permission changes, or threat modeling.",
    "role-automation-expert-style.md": "Before automation, deploy, CI/CD, GitHub ops, browser automation, monitors, or persistent scheduled tasks.",
    "role-agent-runtime-expert-style.md": "Before agent/runtime, MCP, plugin, connector, tool-boundary, NewAPI/media gateway, or multi-agent orchestration work.",
    "role-multimedia-expert-style.md": "Before image generation/editing, visual assets, media prompts, slide visuals, screenshots, or visual content packages.",
    "project-memory-style.md": "Before software project changes or project memory maintenance.",
    "project-agents-style.md": "When creating, refreshing, auditing, or maintaining project AGENTS.md, or when project-local rules, user requirements, safety gates, or verification gates change.",
    "debug-reuse-style.md": "Before debugging or after fixing durable/complex bugs.",
    "skill-router-style.md": "Before any task that may need professional skills.",
    "skill-lifecycle-governance-style.md": "Before installing, deleting, archiving, restoring, updating, auditing, or routing skills.",
    "ui-taste-style.md": "Before UI design, redesign, beautification, frontend screens, or visual QA.",
    "automation-boundary-style.md": "Before actions that write files, update memory, run high-risk commands, or change persistent rules.",
    "product-context-style.md": "Before architecture, UI, API, Tauri, backend, database, or product planning."
  };
  return rules[fileName] || "When selected by routing-core.md.";
}

function buildIndex(skillFiles) {
  const always = ["routing-core.md", "communication-style.md", "memory-reliability-style.md"];
  const lines = [
    "# User Skills Index",
    "",
    "This directory stores evolved user skills: durable, executable preferences and routing rules that help Codex work in the user's preferred way.",
    "",
    "User skills are global user memory and routing context. They live under `$CODEX_HOME/skills/yonghu-preferences/user-skills/`, not inside an individual project.",
    "",
    "## Core Rules",
    "",
    "- Every turn starts by reading this index, `routing-core.md`, and `communication-style.md`.",
    "- Use `memory-reliability-style.md` as the single managed memory gateway whenever memory or project context is involved.",
    "- Then read only the matching user-skill files by `Read When`; do not bulk-load every file.",
    "- User skills guide behavior and routing; they do not replace source code, project docs, official docs, or professional `SKILL.md` files.",
    "- If this index is missing or incomplete, rebuild or complete it from existing global `user-skills/*.md` files.",
    "- Do not infer user preferences that are not present in files.",
    "",
    "## Always Read",
    "",
    "| Skill | Status | Purpose | Read When |",
    "|---|---|---|---|"
  ];

  for (const file of skillFiles.filter((f) => always.includes(f.name))) {
    lines.push(`| \`${file.name}\` | Active | ${filePurpose(file.path)} | ${readWhen(file.name)} |`);
  }

  lines.push("", "## User Skills", "", "| Skill | Status | Purpose | Read When |", "|---|---|---|---|");

  for (const file of skillFiles.filter((f) => !always.includes(f.name) && f.name !== "INDEX.md")) {
    lines.push(`| \`${file.name}\` | Active | ${filePurpose(file.path)} | ${readWhen(file.name)} |`);
  }

  lines.push(
    "",
    "## Change Log",
    "",
    "| Date | Change | Evidence |",
    "|---|---|---|",
    "| 2026-05-30 | Rebuilt user-skills index from existing global user-skill files. | verify-memory-bootstrap.mjs --repair |",
    ""
  );

  return `${lines.join("\n")}\n`;
}

function discoverProjectRoot(startDir) {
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
  let current = path.resolve(startDir || process.cwd());
  while (true) {
    for (const marker of markers) {
      if (fs.existsSync(path.join(current, marker))) {
        return { projectRoot: current, marker };
      }
    }
    const parent = path.dirname(current);
    if (parent === current) return { projectRoot: null, marker: null };
    current = parent;
  }
}

const codexHome = resolveCodexHome();
const home = homeDir();
const basePath =
  existingDir(codexHome, "skills", "yonghu-preferences") ||
  (home ? existingDir(home, ".codex", "skills", "yonghu-preferences") : null) ||
  path.join(codexHome, "skills", "yonghu-preferences");
const userSkillsDir = path.join(basePath, "user-skills");
const indexPath = path.join(userSkillsDir, "INDEX.md");
const roleFiles = [
  "role-mesh-style.md",
  "role-host-style.md",
  "role-architect-style.md",
  "role-coder-style.md",
  "role-debugger-style.md",
  "role-project-assistant-style.md",
  "role-rule-governor-style.md",
  "role-information-expert-style.md",
  "role-copywriting-expert-style.md",
  "role-office-expert-style.md",
  "role-product-expert-style.md",
  "role-design-expert-style.md",
  "role-security-expert-style.md",
  "role-automation-expert-style.md",
  "role-agent-runtime-expert-style.md",
  "role-multimedia-expert-style.md"
];
const required = [
  basePath,
  userSkillsDir,
  path.join(basePath, "references", "profile.md"),
  path.join(userSkillsDir, "routing-core.md"),
  path.join(userSkillsDir, "communication-style.md"),
  path.join(userSkillsDir, "memory-reliability-style.md"),
  ...roleFiles.map((file) => path.join(userSkillsDir, file))
];

const missingRequired = required.filter((p) => !fs.existsSync(p));
const skillFiles = fs.existsSync(userSkillsDir)
  ? fs
      .readdirSync(userSkillsDir)
      .filter((name) => name.endsWith(".md"))
      .map((name) => ({ name, path: path.join(userSkillsDir, name) }))
      .filter((file) => file.name !== "INDEX.md")
      .sort((a, b) => a.name.localeCompare(b.name))
  : [];

let indexExists = fs.existsSync(indexPath);
let missingSections = [];
let missingIndexEntries = [];
let manifestCheck = { v7: false, errors: [] };

function inspectIndex() {
  indexExists = fs.existsSync(indexPath);
  missingSections = [];
  missingIndexEntries = [];
  const text = indexExists ? fs.readFileSync(indexPath, "utf8") : "";
  manifestCheck = inspectV7Bootstrap(codexHome, text);
  if (manifestCheck.v7) {
    missingSections = manifestCheck.errors;
    return;
  }
  if (!indexExists) return;
  for (const section of ["# User Skills Index", "## Core Rules", "## Always Read", "## Change Log"]) {
    if (!text.includes(section)) missingSections.push(section);
  }
  for (const file of skillFiles) {
    if (!text.includes(`\`${file.name}\``)) missingIndexEntries.push(file.name);
  }
}

inspectIndex();
let repaired = false;
const messages = [];

if (repair && !manifestCheck.v7 && fs.existsSync(userSkillsDir) && (!indexExists || missingSections.length || missingIndexEntries.length)) {
  if (indexExists) {
    const backup = `${indexPath}.bak-${new Date().toISOString().replace(/[-:T.Z]/g, "").slice(0, 14)}`;
    fs.copyFileSync(indexPath, backup);
    messages.push(`Backed up index to: ${backup}`);
  }
  fs.writeFileSync(indexPath, buildIndex(skillFiles), "utf8");
  repaired = true;
  messages.push(`Rebuilt index: ${indexPath}`);
  inspectIndex();
}

const project = discoverProjectRoot(process.cwd());
const ok = missingRequired.length === 0 && indexExists && missingSections.length === 0 && missingIndexEntries.length === 0;

process.stdout.write(
  `${JSON.stringify(
    {
      ok,
      repaired,
      manifestContract: manifestCheck.v7 ? "v7" : "legacy",
      repairBlockedByManifest: repair && manifestCheck.v7 && missingSections.length > 0,
      platform: process.platform,
      codexHome,
      globalMemoryRoot: basePath,
      indexPath,
      indexExists,
      userSkillFiles: skillFiles.length,
      missingRequired,
      missingSections,
      missingIndexEntries,
      projectRoot: project.projectRoot,
      projectMarker: project.marker,
      messages
    },
    null,
    2
  )}\n`
);

process.exit(ok ? 0 : 1);
