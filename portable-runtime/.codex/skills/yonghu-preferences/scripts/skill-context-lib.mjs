import fs from "node:fs";
import os from "node:os";
import path from "node:path";

export function runtimeRoot() {
  if (Object.hasOwn(process.env, "CODEX_HOME")) {
    const value = process.env.CODEX_HOME;
    if (!value || !path.isAbsolute(value) || value.trim() !== value) {
      throw new Error("CODEX_HOME must be a non-empty absolute path");
    }
    return path.normalize(value);
  }
  return path.join(os.homedir(), ".codex");
}

function regularFile(file) {
  try {
    const stat = fs.lstatSync(file);
    return stat.isFile() && !stat.isSymbolicLink();
  } catch {
    return false;
  }
}

function readStart(file, maxBytes = 16384) {
  const fd = fs.openSync(file, "r");
  try {
    const buffer = Buffer.alloc(maxBytes);
    const count = fs.readSync(fd, buffer, 0, maxBytes, 0);
    return buffer.subarray(0, count).toString("utf8");
  } finally {
    fs.closeSync(fd);
  }
}

function metadata(file, folder) {
  const lines = readStart(file).split(/\r?\n/);
  if (lines[0]?.trim() !== "---") return { name: folder, description: "" };
  const end = lines.findIndex((line, index) => index > 0 && line.trim() === "---");
  if (end < 0) return { name: folder, description: "" };
  const frontmatter = lines.slice(1, end);
  const name = frontmatter.find((line) => /^name:\s*/.test(line))?.replace(/^name:\s*/, "").trim().replace(/^['"]|['"]$/g, "") || folder;
  const descriptionIndex = frontmatter.findIndex((line) => /^description:\s*/.test(line));
  if (descriptionIndex < 0) return { name, description: "" };
  let description = frontmatter[descriptionIndex].replace(/^description:\s*/, "").trim();
  if ([">", "|", ">-", "|-"].includes(description)) {
    const parts = [];
    for (const line of frontmatter.slice(descriptionIndex + 1)) {
      if (line && !/^\s/.test(line)) break;
      if (line.trim()) parts.push(line.trim());
    }
    description = parts.join(" ");
  }
  return { name, description: description.replace(/^['"]|['"]$/g, "") };
}

export function diskSkills() {
  const root = path.join(runtimeRoot(), "skills");
  if (!fs.existsSync(root) || !fs.lstatSync(root).isDirectory()) {
    throw new Error(`skills directory unavailable: ${root}`);
  }
  const skills = [];
  for (const entry of fs.readdirSync(root, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const file = path.join(root, entry.name, "SKILL.md");
    if (!regularFile(file)) continue;
    const { name, description } = metadata(file, entry.name);
    skills.push({ name, description, folder: entry.name, path: file });
  }
  return skills.sort((a, b) => a.name.localeCompare(b.name));
}

export function queryTerms(query) {
  const normalized = query.normalize("NFKC").toLowerCase();
  const words = normalized.match(/[a-z0-9][a-z0-9.+_-]*|\p{Script=Han}+/gu) || [];
  const terms = new Set();
  for (const word of words) {
    if (word.length < 2) continue;
    terms.add(word);
  }
  return [...terms];
}

export function scoreSkill(skill, terms) {
  const name = `${skill.name} ${skill.folder}`.normalize("NFKC").toLowerCase();
  const description = skill.description.normalize("NFKC").toLowerCase();
  const matched = terms.filter((term) => name.includes(term) || description.includes(term));
  const score = matched.reduce((total, term) => total + (name.includes(term) ? 3 : 1), 0);
  return { score, matched };
}

export function sourceAlias(name) {
  if (!name.startsWith("source:")) return null;
  const file = path.join(runtimeRoot(), "skills", "yonghu-preferences", "references", "paishu-source-capability-registry.json");
  if (!regularFile(file)) return null;
  const registry = JSON.parse(fs.readFileSync(file, "utf8"));
  return registry.records?.find((record) => record.source_alias === name)?.canonical_skill_name || null;
}
