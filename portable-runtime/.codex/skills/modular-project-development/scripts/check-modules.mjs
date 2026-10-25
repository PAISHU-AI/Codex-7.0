#!/usr/bin/env node

import crypto from "node:crypto";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";

const SNAPSHOT_SCHEMA = "paishu-module-baseline/v1";
const REGISTRY_SCHEMA = "paishu-modules/v1";
const DEFAULT_LIMIT = 1000;
const SOURCE_EXTENSIONS = new Set([
  ".c", ".cc", ".cpp", ".cs", ".css", ".ex", ".exs", ".go", ".h", ".hpp",
  ".html", ".java", ".js", ".jsx", ".kt", ".kts", ".lua", ".mjs", ".mm",
  ".php", ".pl", ".pm", ".py", ".rb", ".rs", ".scala", ".sh", ".sql",
  ".swift", ".ts", ".tsx", ".vue", ".zig",
]);
const DEFAULT_EXCLUDED = [
  ".git/", ".hg/", ".svn/", ".next/", ".nuxt/", ".output/", ".turbo/",
  ".venv/", "__pycache__/", "build/", "coverage/", "dist/", "node_modules/",
  "target/", "vendor/", "00_RUNTIME_GOVERNANCE/audits/",
  "00_RUNTIME_GOVERNANCE/evolution/", "00_RUNTIME_GOVERNANCE/queues/",
  "00_RUNTIME_GOVERNANCE/remediation/", "downloaded-skills/", "memory_staging/",
  "缓存/", "输出/",
];
const MODULE_HEADINGS = [
  "## Responsibility", "## Public Interface", "## Dependencies", "## Validation",
];
const PUBLIC_ENTRY_BASENAMES = new Set([
  "Cargo.toml", "MODULE.md", "package.json", "mod.rs",
]);

function fail(message) {
  throw new Error(message);
}

function sha256(data) {
  return crypto.createHash("sha256").update(data).digest("hex");
}

function canonical(value) {
  if (Array.isArray(value)) return `[${value.map(canonical).join(",")}]`;
  if (value && typeof value === "object") {
    return `{${Object.keys(value).sort().map((key) => `${JSON.stringify(key)}:${canonical(value[key])}`).join(",")}}`;
  }
  return JSON.stringify(value);
}

function normalizeRelative(value) {
  const normalized = value.split(path.sep).join("/").replace(/^\.\//, "");
  if (!normalized || normalized === "." || normalized.startsWith("../") || path.isAbsolute(value)) {
    fail(`invalid project-relative path: ${value}`);
  }
  return normalized;
}

function parseArgs(argv) {
  const options = { root: process.cwd(), changed: false, all: false, requireModules: false, format: "human", files: [] };
  for (let index = 0; index < argv.length; index += 1) {
    const token = argv[index];
    if (token === "--root") options.root = argv[++index];
    else if (token === "--changed") options.changed = true;
    else if (token === "--all") options.all = true;
    else if (token === "--baseline") options.baseline = argv[++index];
    else if (token === "--snapshot") options.snapshot = argv[++index];
    else if (token === "--require-modules") options.requireModules = true;
    else if (token === "--format") options.format = argv[++index];
    else if (token === "--files") {
      while (argv[index + 1] && !argv[index + 1].startsWith("--")) options.files.push(argv[++index]);
    } else if (token === "--help" || token === "-h") options.help = true;
    else fail(`unknown argument: ${token}`);
  }
  const modes = Number(options.changed) + Number(options.all) + Number(Boolean(options.baseline)) + Number(options.files.length > 0);
  if (!options.snapshot && modes !== 1) fail("choose exactly one of --changed, --all, --baseline, or --files");
  if (options.snapshot && modes !== 0) fail("--snapshot cannot be combined with a check mode");
  if (!new Set(["human", "json"]).has(options.format)) fail("--format must be human or json");
  return options;
}

function usage() {
  return `Usage:
  check-modules.mjs --root <project> --changed [--require-modules] [--format json]
  check-modules.mjs --root <project> --all [--require-modules] [--format json]
  check-modules.mjs --root <project> --snapshot <baseline.json>
  check-modules.mjs --root <project> --baseline <baseline.json> [--require-modules]
  check-modules.mjs --root <project> --files <path...> [--require-modules]
`;
}

function resolveRoot(input) {
  const resolved = fs.realpathSync(path.resolve(input));
  const info = fs.lstatSync(resolved);
  if (!info.isDirectory() || info.isSymbolicLink()) fail("root must be a real directory");
  return { path: resolved, dev: info.dev, ino: info.ino };
}

function isExcluded(relative, exclusions) {
  const candidate = `${relative.replace(/\/$/, "")}/`;
  return exclusions.some((prefix) => candidate.startsWith(prefix));
}

function loadRegistry(root) {
  const registryPath = path.join(root.path, ".paishu-modules.json");
  if (!fs.existsSync(registryPath)) {
    return { path: null, lineLimit: DEFAULT_LIMIT, exclusions: DEFAULT_EXCLUDED, modules: [], errors: [] };
  }
  const value = JSON.parse(fs.readFileSync(registryPath, "utf8"));
  const errors = [];
  if (value.schema_version !== REGISTRY_SCHEMA) errors.push(`registry schema must be ${REGISTRY_SCHEMA}`);
  const lineLimit = Number.isInteger(value.line_limit) && value.line_limit > 0 ? value.line_limit : DEFAULT_LIMIT;
  if (value.line_limit !== undefined && lineLimit !== value.line_limit) errors.push("registry line_limit must be a positive integer");
  const declaredExclusions = Array.isArray(value.excluded_paths) ? value.excluded_paths : [];
  const exclusions = [...DEFAULT_EXCLUDED];
  for (const item of declaredExclusions) {
    try {
      exclusions.push(`${normalizeRelative(String(item)).replace(/\/$/, "")}/`);
    } catch (error) {
      errors.push(String(error.message));
    }
  }
  const modules = [];
  const ids = new Set();
  const roots = new Set();
  for (const raw of Array.isArray(value.modules) ? value.modules : []) {
    const id = typeof raw.id === "string" ? raw.id.trim() : "";
    let moduleRoot = "";
    try { moduleRoot = normalizeRelative(String(raw.root || "")); } catch (error) { errors.push(String(error.message)); }
    if (!id) errors.push("module id is required");
    if (ids.has(id)) errors.push(`duplicate module id: ${id}`);
    if (moduleRoot && roots.has(moduleRoot)) errors.push(`duplicate module root: ${moduleRoot}`);
    ids.add(id); if (moduleRoot) roots.add(moduleRoot);
    const dependencies = Array.isArray(raw.dependencies) ? raw.dependencies.map(String) : [];
    const validation = Array.isArray(raw.validation) ? raw.validation.filter((item) => typeof item === "string" && item.trim()) : [];
    if (!validation.length) errors.push(`module ${id || "(missing)"} has no validation evidence`);
    modules.push({ id, root: moduleRoot, dependencies, validation });
  }
  for (const module of modules) {
    for (const dependency of module.dependencies) if (!ids.has(dependency)) errors.push(`module ${module.id} has unknown dependency ${dependency}`);
  }
  for (let left = 0; left < modules.length; left += 1) {
    for (let right = left + 1; right < modules.length; right += 1) {
      const a = modules[left]; const b = modules[right];
      if (a.root && b.root && (a.root.startsWith(`${b.root}/`) || b.root.startsWith(`${a.root}/`))) {
        errors.push(`overlapping module roots: ${a.root} and ${b.root}`);
      }
    }
  }
  const byId = new Map(modules.map((module) => [module.id, module]));
  const visiting = new Set(); const visited = new Set();
  function visit(id, chain = []) {
    if (visiting.has(id)) { errors.push(`module dependency cycle: ${[...chain, id].join(" -> ")}`); return; }
    if (visited.has(id) || !byId.has(id)) return;
    visiting.add(id);
    for (const dependency of byId.get(id).dependencies) visit(dependency, [...chain, id]);
    visiting.delete(id); visited.add(id);
  }
  for (const id of ids) visit(id);
  return { path: registryPath, lineLimit, exclusions, modules, errors };
}

function walkFiles(root, exclusions) {
  const rows = [];
  const stack = [root.path];
  while (stack.length) {
    const directory = stack.pop();
    for (const entry of fs.readdirSync(directory, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
      const absolute = path.join(directory, entry.name);
      const relative = path.relative(root.path, absolute).split(path.sep).join("/");
      if (isExcluded(relative, exclusions)) continue;
      const info = fs.lstatSync(absolute);
      if (info.isSymbolicLink()) continue;
      if (entry.isDirectory()) stack.push(absolute);
      else if (entry.isFile()) rows.push(relative);
    }
  }
  return rows.sort();
}

function fileRecord(root, relative) {
  const absolute = path.join(root.path, relative);
  const info = fs.lstatSync(absolute);
  if (!info.isFile() || info.isSymbolicLink()) fail(`source path is not a plain file: ${relative}`);
  const data = fs.readFileSync(absolute);
  return { path: relative, size: data.length, mode: info.mode & 0o777, sha256: sha256(data) };
}

function rootBinding(root) {
  return sha256(Buffer.from(canonical({ realpath: root.path, dev: root.dev, ino: root.ino })));
}

function createSnapshot(root, registry, destination) {
  const files = walkFiles(root, registry.exclusions).map((relative) => fileRecord(root, relative));
  const snapshot = {
    schema_version: SNAPSHOT_SCHEMA,
    created_at: new Date().toISOString(),
    root_realpath: root.path,
    root_dev: root.dev,
    root_ino: root.ino,
    root_binding_sha256: rootBinding(root),
    files,
  };
  const target = path.resolve(destination);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, `${JSON.stringify(snapshot, null, 2)}\n`, { flag: "wx", mode: 0o600 });
  return { ok: true, mode: "snapshot", snapshot: target, file_count: files.length, root_binding_sha256: snapshot.root_binding_sha256 };
}

function changedFromBaseline(root, registry, baselinePath) {
  const baseline = JSON.parse(fs.readFileSync(path.resolve(baselinePath), "utf8"));
  if (baseline.schema_version !== SNAPSHOT_SCHEMA) fail("invalid baseline schema");
  if (baseline.root_realpath !== root.path || baseline.root_dev !== root.dev || baseline.root_ino !== root.ino || baseline.root_binding_sha256 !== rootBinding(root)) {
    fail("baseline root binding mismatch");
  }
  const before = new Map(baseline.files.map((row) => [row.path, row]));
  const afterRows = walkFiles(root, registry.exclusions).map((relative) => fileRecord(root, relative));
  const after = new Map(afterRows.map((row) => [row.path, row]));
  const changes = [];
  for (const [relative, row] of before) {
    if (!after.has(relative)) changes.push({ status: "D", path: relative });
    else if (canonical(row) !== canonical(after.get(relative))) changes.push({ status: "M", path: relative });
  }
  for (const relative of after.keys()) if (!before.has(relative)) changes.push({ status: "A", path: relative });
  return changes.sort((a, b) => a.path.localeCompare(b.path));
}

function git(root, args) {
  const result = spawnSync("git", ["-C", root.path, ...args], { encoding: "utf8" });
  if (result.status !== 0) fail((result.stderr || result.stdout || "git command failed").trim());
  return result.stdout;
}

function changedFromGit(root) {
  git(root, ["rev-parse", "--show-toplevel"]);
  const output = git(root, ["diff", "--name-status", "-z", "--find-renames", "HEAD"]);
  const tokens = output.split("\0").filter(Boolean);
  const changes = [];
  for (let index = 0; index < tokens.length;) {
    const status = tokens[index++];
    if (/^[RC]/.test(status)) {
      const oldPath = normalizeRelative(tokens[index++]);
      const newPath = normalizeRelative(tokens[index++]);
      changes.push({ status: status[0], path: newPath, old_path: oldPath });
    } else {
      changes.push({ status: status[0], path: normalizeRelative(tokens[index++]) });
    }
  }
  const untracked = git(root, ["ls-files", "--others", "--exclude-standard", "-z"]).split("\0").filter(Boolean);
  for (const relative of untracked) changes.push({ status: "A", path: normalizeRelative(relative), untracked: true });
  return changes.sort((a, b) => a.path.localeCompare(b.path));
}

function sourceLike(relative) {
  const basename = path.basename(relative);
  return SOURCE_EXTENSIONS.has(path.extname(relative).toLowerCase()) || PUBLIC_ENTRY_BASENAMES.has(basename) || basename === "MODULE.md";
}

function physicalLines(data) {
  if (!data.length) return 0;
  let lines = 1;
  for (const byte of data) if (byte === 10) lines += 1;
  if (data[data.length - 1] === 10) lines -= 1;
  return lines;
}

function findModuleDoc(root, relative) {
  let current = path.dirname(path.join(root.path, relative));
  while (current === root.path || current.startsWith(`${root.path}${path.sep}`)) {
    const candidate = path.join(current, "MODULE.md");
    if (fs.existsSync(candidate) && fs.lstatSync(candidate).isFile()) return candidate;
    if (current === root.path) break;
    current = path.dirname(current);
  }
  return null;
}

function registryModule(registry, relative) {
  const matches = registry.modules.filter((module) => relative === module.root || relative.startsWith(`${module.root}/`));
  matches.sort((a, b) => b.root.length - a.root.length);
  return matches[0] || null;
}

function isPublicEntry(relative) {
  const basename = path.basename(relative);
  return PUBLIC_ENTRY_BASENAMES.has(basename) || /^(index|lib|main)\.[^.]+$/.test(basename);
}

function inspect(root, registry, changes, options) {
  const errors = [...registry.errors];
  const warnings = [];
  const files = [];
  const affectedModules = new Map();
  for (const change of changes) {
    const relative = normalizeRelative(change.path);
    if (isExcluded(relative, registry.exclusions) || !sourceLike(relative)) continue;
    const absolute = path.join(root.path, relative);
    const exists = fs.existsSync(absolute);
    let lineCount = null;
    if (exists && change.status !== "D") {
      const info = fs.lstatSync(absolute);
      if (info.isSymbolicLink() || !info.isFile()) errors.push(`${relative}: changed source must be a plain file`);
      else {
        lineCount = physicalLines(fs.readFileSync(absolute));
        if (lineCount > registry.lineLimit) errors.push(`${relative}: ${lineCount} physical lines exceeds limit ${registry.lineLimit}`);
      }
    }
    const doc = exists ? findModuleDoc(root, relative) : null;
    const module = registryModule(registry, relative);
    if (options.requireModules && !doc && !module) errors.push(`${relative}: no MODULE.md or registry module evidence`);
    if (doc) {
      const text = fs.readFileSync(doc, "utf8");
      for (const heading of MODULE_HEADINGS) if (!text.includes(heading)) errors.push(`${path.relative(root.path, doc)}: missing ${heading}`);
    }
    if (module) affectedModules.set(module.id, module);
    files.push({ ...change, path: relative, exists, physical_lines: lineCount, module_id: module?.id || null, module_doc: doc ? path.relative(root.path, doc).split(path.sep).join("/") : null, public_entry_candidate: isPublicEntry(relative) });
  }
  if (options.requireModules && registry.modules.length) {
    for (const file of files.filter((item) => item.public_entry_candidate && item.module_id)) {
      const reverse = registry.modules.filter((candidate) => candidate.dependencies.includes(file.module_id));
      for (const dependent of reverse) {
        if (!dependent.validation.length) errors.push(`${file.path}: reverse dependent ${dependent.id} lacks validation evidence`);
      }
    }
  }
  if (!files.length) warnings.push("no changed self-maintained source files in scope");
  const mode = options.changed ? "changed" : options.all ? "all" : options.baseline ? "baseline" : "files";
  return {
    ok: errors.length === 0,
    schema_version: "paishu-module-check/v1",
    mode,
    root: root.path,
    scope_complete: mode !== "files",
    require_modules: options.requireModules,
    line_limit: registry.lineLimit,
    registry: registry.path ? path.relative(root.path, registry.path).split(path.sep).join("/") : null,
    change_count: changes.length,
    inspected_source_count: files.length,
    affected_modules: [...affectedModules.keys()].sort(),
    files,
    errors,
    warnings,
  };
}

function renderHuman(result) {
  if (result.mode === "snapshot") return `PASS snapshot files=${result.file_count} root_binding=${result.root_binding_sha256}\n${result.snapshot}`;
  const lines = [
    `${result.ok ? "PASS" : "FAIL"} modular-project-development mode=${result.mode} scope_complete=${result.scope_complete}`,
    `changes=${result.change_count} inspected_sources=${result.inspected_source_count} line_limit=${result.line_limit}`,
  ];
  for (const error of result.errors) lines.push(`ERROR ${error}`);
  for (const warning of result.warnings) lines.push(`WARN ${warning}`);
  for (const file of result.files) lines.push(`${file.status} ${file.path} lines=${file.physical_lines ?? "deleted"} module=${file.module_id || file.module_doc || "none"}`);
  return lines.join("\n");
}

function main() {
  let options;
  try {
    options = parseArgs(process.argv.slice(2));
    if (options.help) { process.stdout.write(usage()); return 0; }
    const root = resolveRoot(options.root);
    const registry = loadRegistry(root);
    let result;
    if (options.snapshot) result = createSnapshot(root, registry, options.snapshot);
    else {
      const changes = options.changed
        ? changedFromGit(root)
        : options.all
          ? walkFiles(root, registry.exclusions).map((relative) => ({ status: "F", path: relative }))
          : options.baseline
            ? changedFromBaseline(root, registry, options.baseline)
            : options.files.map((relative) => ({ status: "S", path: normalizeRelative(relative) }));
      result = inspect(root, registry, changes, options);
    }
    process.stdout.write(`${options.format === "json" ? JSON.stringify(result, null, 2) : renderHuman(result)}\n`);
    return result.ok ? 0 : 1;
  } catch (error) {
    const result = { ok: false, schema_version: "paishu-module-check/v1", error: error.message };
    process.stderr.write(`${options?.format === "json" ? JSON.stringify(result, null, 2) : `FAIL ${error.message}`}\n`);
    return 2;
  }
}

process.exitCode = main();
