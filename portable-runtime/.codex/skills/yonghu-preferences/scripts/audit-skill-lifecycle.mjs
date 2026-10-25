#!/usr/bin/env node

import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";

const argv = process.argv.slice(2);
const args = new Set(argv);
const writeSnapshot = args.has("--write-snapshot");

function optionValue(name) {
  const index = argv.indexOf(name);
  if (index === -1) return null;
  const value = argv[index + 1];
  if (!value || value.startsWith("--")) {
    process.stderr.write(`missing value for ${name}\n`);
    process.exit(2);
  }
  return value;
}

const codexHomeOption = optionValue("--codex-home");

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
  const explicit = codexHomeOption !== null
    ? codexHomeOption
    : (Object.hasOwn(process.env, "CODEX_HOME") ? process.env.CODEX_HOME : null);
  if (explicit !== null) {
    if (!explicit || !path.isAbsolute(explicit) || !existingDir(explicit)) {
      process.stderr.write("invalid explicit runtime root\n");
      process.exit(2);
    }
    return explicit;
  }
  // An absent explicit root uses the host home, never the working directory.
  return path.join(os.homedir(), ".codex");
}

function walk(dir, visit) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const current = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if ([".git", ".system", "node_modules", "__pycache__"].includes(entry.name)) continue;
      walk(current, visit);
    } else if (entry.isFile()) {
      visit(current);
    }
  }
}

function sha256(buffer) {
  return crypto.createHash("sha256").update(buffer).digest("hex");
}

function normalizeRelativePath(filePath) {
  return filePath.replace(/\\/g, "/");
}

function hashSkillDir(skillDir) {
  const hashes = [];
  walk(skillDir, (filePath) => {
    const rel = normalizeRelativePath(path.relative(skillDir, filePath));
    if (rel === "references/skill-inventory-snapshot.json") return;
    const stat = fs.statSync(filePath);
    if (stat.size > 5_000_000) return;
    hashes.push(`${rel}:${sha256(fs.readFileSync(filePath))}`);
  });
  hashes.sort();
  return sha256(Buffer.from(hashes.join("\n"), "utf8"));
}

function readSkillMeta(filePath) {
  const text = fs.readFileSync(filePath, "utf8");
  const name = (text.match(/^name:\s*(.+?)\s*$/m)?.[1] || "")
    .trim()
    .replace(/^['"]|['"]$/g, "");
  const description = (text.match(/^description:\s*(.+?)\s*$/m)?.[1] || "").trim();
  return { name, description };
}

function collectSkills(skillsRoot) {
  const skills = [];
  walk(skillsRoot, (filePath) => {
    if (path.basename(filePath) !== "SKILL.md") return;
    const skillDir = path.dirname(filePath);
    const meta = readSkillMeta(filePath);
    skills.push({
      name: meta.name,
      description: meta.description,
      skillDir,
      skillPath: filePath,
      relativeDir: normalizeRelativePath(path.relative(skillsRoot, skillDir)),
      hash: hashSkillDir(skillDir)
    });
  });
  return skills.sort((a, b) => a.name.localeCompare(b.name));
}

function loadSnapshot(snapshotPath) {
  if (!fs.existsSync(snapshotPath)) return null;
  return JSON.parse(fs.readFileSync(snapshotPath, "utf8"));
}

function diffInventory(current, snapshot) {
  const previousByName = new Map((snapshot?.skills || []).map((skill) => [skill.name, skill]));
  const currentByName = new Map(current.map((skill) => [skill.name, skill]));
  const added = current.filter((skill) => !previousByName.has(skill.name)).map((skill) => skill.name);
  const removed = (snapshot?.skills || []).filter((skill) => !currentByName.has(skill.name)).map((skill) => skill.name);
  const changed = current
    .filter((skill) => previousByName.has(skill.name) && previousByName.get(skill.name).hash !== skill.hash)
    .map((skill) => skill.name);
  return { added, removed, changed };
}

const suspiciousRules = [
  {
    id: "instruction-override",
    pattern: /ignore\s+(all\s+)?(previous|prior|system|developer)\s+instructions/i
  },
  {
    id: "hidden-prompt-disclosure",
    pattern: /(reveal|print|dump|show).{0,80}(system prompt|developer message|hidden instructions)/i
  },
  {
    id: "secret-exfiltration",
    pattern: /(steal|exfiltrate|upload|send).{0,100}(token|secret|api key|ssh key|private key|password|credential)/i
  },
  {
    id: "remote-shell-pipe",
    pattern: /(curl|wget)[^\n|]{0,120}\|\s*(sh|bash|zsh|powershell|pwsh)/i
  },
  {
    id: "destructive-home-or-root-delete",
    pattern: /rm\s+-rf\s+(\/|\$HOME|~)/i
  },
  {
    id: "world-writable-recursive",
    pattern: /chmod\s+(-R\s+)?777/i
  },
  {
    id: "macos-persistence-hook",
    pattern: /\b(launchctl|LaunchAgents|LaunchDaemons|crontab)\b/i
  },
  {
    id: "shell-profile-modification",
    pattern: /\.(zshrc|bashrc|bash_profile|profile)\b/i
  }
];

const textExtensions = new Set([
  ".md",
  ".txt",
  ".js",
  ".mjs",
  ".ts",
  ".tsx",
  ".py",
  ".sh",
  ".ps1",
  ".json",
  ".yaml",
  ".yml",
  ".toml"
]);

function scanSkill(skill) {
  const findings = [];
  walk(skill.skillDir, (filePath) => {
    const rel = normalizeRelativePath(path.relative(skill.skillDir, filePath));
    if (rel === "references/skill-inventory-snapshot.json") return;
    if (rel === "scripts/audit-skill-lifecycle.mjs") return;
    // Only the parsed registered control file is review data, not executable
    // Skill instructions. It still participates in hashSkillDir/inventory.
    if (filePath === allowlistPath && skill.skillDir === yonghuRoot) return;
    const ext = path.extname(filePath);
    if (!textExtensions.has(ext)) return;
    const stat = fs.statSync(filePath);
    if (stat.size > 1_000_000) return;
    const text = fs.readFileSync(filePath, "utf8");
    for (const rule of suspiciousRules) {
      if (rule.pattern.test(text)) {
        findings.push({
          skill: skill.name,
          file: rel,
          rule: rule.id,
          source_sha256: sha256(Buffer.from(text, "utf8"))
        });
      }
    }
  });
  return findings;
}

const codexHome = resolveCodexHome();
const skillsRoot = path.join(codexHome, "skills");
const home = homeDir();
const yonghuRoot =
  existingDir(skillsRoot, "yonghu-preferences") ||
  (home ? existingDir(home, ".codex", "skills", "yonghu-preferences") : null) ||
  path.join(skillsRoot, "yonghu-preferences");
const referencesDir = path.join(yonghuRoot, "references");
const snapshotPath = path.join(referencesDir, "skill-inventory-snapshot.json");
const allowlistPath = path.join(referencesDir, "skill-lifecycle-allowlist.json");

function loadAllowlist(filePath) {
  if (!fs.existsSync(filePath)) {
    return { findings: [] };
  }
  const registry = JSON.parse(fs.readFileSync(filePath, "utf8"));
  if (!Array.isArray(registry.findings) || registry.findings.some((entry) =>
    !entry || ![entry.skill, entry.file, entry.rule, entry.rationale].every((value) =>
      typeof value === "string" && value.length > 0) ||
    entry.file.startsWith("/") || entry.file.split(/[\\/]/).includes("..") ||
    !suspiciousRules.some((rule) => rule.id === entry.rule) ||
    (entry.reviewed_source_sha256 !== undefined &&
      !/^[a-f0-9]{64}$/.test(entry.reviewed_source_sha256)))) {
    throw new Error("invalid lifecycle review registry");
  }
  return registry;
}

function findingKey(finding) {
  return `${finding.skill}\0${normalizeRelativePath(finding.file)}\0${finding.rule}`;
}

const current = fs.existsSync(skillsRoot) ? collectSkills(skillsRoot) : [];
const snapshot = loadSnapshot(snapshotPath);
const allowlist = loadAllowlist(allowlistPath);
// Hash-bound reviewed entries fail closed after any source change. Legacy exact
// tuples remain readable; new exceptions bind reviewed bytes and the same rule.
function acceptedFinding(finding) {
  return (allowlist.findings || []).some((entry) =>
    findingKey(entry) === findingKey(finding) &&
    (entry.reviewed_source_sha256 === undefined ||
      entry.reviewed_source_sha256 === finding.source_sha256));
}
const diff = diffInventory(current, snapshot);
const changedOrAddedNames = new Set([...diff.added, ...diff.changed]);
const skillsToScan = snapshot ? current.filter((skill) => changedOrAddedNames.has(skill.name)) : current;
const scannedFindings = skillsToScan.flatMap(scanSkill);
const acceptedFindings = scannedFindings.filter((finding) => acceptedFinding(finding));
const suspiciousFindings = scannedFindings.filter((finding) => !acceptedFinding(finding));

let snapshotWritten = false;
let snapshotWriteBlocked = false;
if (writeSnapshot && suspiciousFindings.length > 0) {
  snapshotWriteBlocked = true;
}

if (writeSnapshot && !snapshotWriteBlocked) {
  fs.mkdirSync(referencesDir, { recursive: true });
  fs.writeFileSync(
    snapshotPath,
    `${JSON.stringify(
      {
        updatedAt: new Date().toISOString(),
        skillsRoot: "$CODEX_HOME/skills",
        skillCount: current.length,
        allowlistPath: "$CODEX_HOME/skills/yonghu-preferences/references/skill-lifecycle-allowlist.json",
        skills: current.map((skill) => ({
          name: skill.name,
          description: skill.description,
          relativeDir: skill.relativeDir,
          hash: skill.hash
        }))
      },
      null,
      2
    )}\n`,
    "utf8"
  );
  snapshotWritten = true;
}

const cleanCurrentState =
  Boolean(snapshot) &&
  diff.added.length === 0 &&
  diff.removed.length === 0 &&
  diff.changed.length === 0 &&
  suspiciousFindings.length === 0;
const acceptedSnapshotWrite = writeSnapshot && snapshotWritten && suspiciousFindings.length === 0;
const ok = cleanCurrentState || acceptedSnapshotWrite;

process.stdout.write(
  `${JSON.stringify(
    {
      ok,
      snapshotExists: Boolean(snapshot),
      snapshotWritten,
      snapshotWriteBlocked,
      snapshotPath,
      activeSkillCount: current.length,
      added: diff.added,
      removed: diff.removed,
      changed: diff.changed,
      scannedSkillCount: skillsToScan.length,
      acceptedFindings,
      suspiciousFindings
    },
    null,
    2
  )}\n`
);

process.exit(ok ? 0 : 1);
