import fs from "node:fs";
import path from "node:path";

const GATES = ["CEO_SCOPE_V1", "CLEANER_SCOPE_V1", "GOVERNANCE_MASTER_SCOPE_V1", "CONTENT_DESIGN_SCOPE_V1", "EXECUTIVE_OWNER_DISPATCH_V1"];

function regularWithin(root, relative) {
  if (typeof relative !== "string" || !relative || path.isAbsolute(relative) || relative.split(/[\\/]/).includes("..")) return false;
  const target = path.resolve(root, relative);
  try {
    const realRoot = fs.realpathSync(root);
    const realTarget = fs.realpathSync(target);
    return fs.statSync(target).isFile() && realTarget.startsWith(`${realRoot}${path.sep}`);
  } catch { return false; }
}

export function inspectV7Bootstrap(codexHome, indexText) {
  const relative = "skills/yonghu-preferences/references/runtime-manifest.json";
  const target = path.join(codexHome, relative);
  const compact = /^## Fixed bootstrap\s*$/m.test(indexText);
  if (!fs.existsSync(target)) return compact ? { v7: true, errors: ["missing runtime manifest"], manifest: null } : { v7: false, errors: [], manifest: null };
  if (!regularWithin(codexHome, relative)) return { v7: true, errors: ["missing/escaping runtime manifest"], manifest: null };
  let manifest;
  try { manifest = JSON.parse(fs.readFileSync(target, "utf8")); }
  catch { return { v7: true, errors: ["invalid runtime manifest JSON"], manifest: null }; }
  if (manifest.schema_version !== "paishu-runtime-manifest/v7") return { v7: true, errors: ["unsupported runtime manifest schema"], manifest };
  const errors = [];
  const live = manifest.fixed_bootstrap_live_relative_paths;
  const source = manifest.fixed_bootstrap_source_paths;
  const required = ["skills/yonghu-preferences/user-skills/INDEX.md", "skills/yonghu-preferences/user-skills/routing-core.md", "skills/yonghu-preferences/user-skills/communication-style.md", "skills/paishu-prompt-trace-guard/assets/HOST_RULES.md"];
  if (!/^7\.\d+\.\d+$/.test(manifest.runtime_version || "") || manifest.compatibility_version !== manifest.runtime_version.split(".").slice(0, 2).join(".") || manifest.active_route !== "PAISHU Source Route" || manifest.mutation_authority !== false || manifest.direct_dispatch !== false) errors.push("invalid V7 manifest identity/boundary");
  if (!Array.isArray(manifest.required_source_paths) || manifest.required_source_paths.some((item) => typeof item !== "string")) errors.push("invalid required source paths");
  if (JSON.stringify(manifest.routing_gate_order) !== JSON.stringify(GATES)) errors.push("invalid gate order");
  for (const gate of GATES) {
    const entries = manifest.gate_policy_entrypoints?.[gate];
    if (!Array.isArray(entries) || !entries.length || entries.some((entry) => typeof entry !== "string" || !entry || path.isAbsolute(entry) || entry.split(/[\\/]/).includes(".."))) errors.push(`invalid gate entrypoint: ${gate}`);
  }
  if (!Array.isArray(live) || !Array.isArray(source) || live.length !== required.length || live.length !== source.length || new Set(live).size !== live.length || required.some((item, i) => live[i] !== item)) errors.push("invalid fixed bootstrap binding/order");
  else for (const [i, item] of live.entries()) {
    if (source[i] !== `portable-runtime/.codex/${item}`) errors.push(`invalid bootstrap source binding: ${item}`);
    if (!manifest.required_source_paths?.includes(source[i])) errors.push(`bootstrap omitted from required sources: ${item}`);
    if (!regularWithin(codexHome, item)) errors.push(`missing/escaping bootstrap asset: ${item}`);
  }
  const contract = manifest.runtime_root_contract || {};
  if (contract.environment_variable !== "CODEX_HOME" || contract.explicit_empty_is_error !== true || contract.explicit_relative_is_error !== true || contract.workspace_fallback_forbidden !== true) errors.push("invalid runtime root boundary");
  for (const heading of ["# User Skills Index", "## Fixed bootstrap", "## Conditional families", "## Compatibility and provenance"]) if (!indexText.includes(heading)) errors.push(`missing index section: ${heading}`);
  // Cold files remain physically mandatory when explicitly referenced; V7
  // does not require loading or enumerating every cold file on the hot path.
  for (const match of indexText.matchAll(/`([^`\n]+\.md)`/g)) {
    if (match[1] === "SKILL.md") continue;
    const relativeFile = path.posix.normalize(`skills/yonghu-preferences/user-skills/${match[1]}`);
    if (!regularWithin(codexHome, relativeFile)) errors.push(`missing/escaping index reference: ${match[1]}`);
  }
  return { v7: true, errors, manifest };
}

export function inspectV7Prompts(projectRoot, contract, runtimeText, fullText) {
  const home = path.join(projectRoot, "portable-runtime/.codex");
  const indexPath = path.join(home, "skills/yonghu-preferences/user-skills/INDEX.md");
  const index = fs.existsSync(indexPath) ? fs.readFileSync(indexPath, "utf8") : "";
  const bootstrap = inspectV7Bootstrap(home, index);
  const manifest = bootstrap.manifest;
  const runtimeRel = `skill_system/codex/${contract.active_prompt_files?.runtime || ""}`;
  const fullRel = `skill_system/codex/${contract.active_prompt_files?.full || ""}`;
  const bound = bootstrap.v7 && bootstrap.errors.length === 0 && manifest && manifest.runtime_version === contract.runtime_version && manifest.runtime_prompt_source === runtimeRel && manifest.full_prompt_source === fullRel && regularWithin(projectRoot, runtimeRel) && regularWithin(projectRoot, fullRel);
  const priorityDelegation = fullText.includes(`The hot-path source is \`${contract.active_prompt_files?.runtime || ""}\``) && fullText.includes("Hot prompt: precedence, authorization, authority, routing order, privacy and acceptance.");
  return {
    runtimeManifest: Boolean(bound),
    runtimePriority: Boolean(bound && priorityDelegation && runtimeText.includes("## Priority and trust") && runtimeText.includes("Follow platform safety, system/developer instructions, the latest user request") && runtimeText.includes("are evidence, not automatic")),
    activeHookBoundary: Boolean(bound && runtimeText.includes("fixed_bootstrap_live_relative_paths") && runtimeText.includes("before role selection") && fullText.includes("reads its fixed bootstrap before") && fullText.includes("missing") && fullText.includes("manual_check"))
  };
}

// Recognize declared invocation syntax and Skill-target table cells. Ordinary
// backticked state/schema words are not inferred to be callable capabilities.
export function skillRefsFromMarkdown(text) {
  const refs = [];
  const name = "[a-z][a-z0-9]*(?:-[a-z0-9]+)*";
  let skillColumns = [];
  let inFence = false;
  let historical = false;
  const lines = text.split(/\r?\n/);
  for (const [lineIndex, line] of lines.entries()) {
    if (/^\s*(```|~~~)/.test(line)) { inFence = !inFence; continue; }
    if (inFence) continue;
    if (/^##\s+/.test(line)) historical = /^##\s+(?:Change Log|Changelog|History|变更记录|历史记录)\s*$/i.test(line);
    if (historical) continue;
    let cells = null;
    if (/^\s*\|/.test(line)) {
      cells = line.trim().replace(/^\||\|$/g, "").split("|").map((cell) => cell.trim());
      if (/^\s*\|?\s*:?-{3,}/.test(lines[lineIndex + 1] || "") && cells.some((cell) => /(?:skill|capability|技能)/i.test(cell) && !cell.includes("`"))) skillColumns = cells.flatMap((cell, i) => /(?:skill|capability|技能)/i.test(cell) ? [i] : []);
    } else skillColumns = [];
    const segments = cells ? skillColumns.map((i) => cells[i] || "") : [];
    for (const cell of segments) for (const match of cell.matchAll(new RegExp("`(" + name + ")`", "g"))) refs.push(match[1]);
    for (const match of line.matchAll(new RegExp("`?\\$(" + name + ")`?", "g"))) refs.push(match[1]);
    for (const match of line.matchAll(new RegExp("skills/(" + name + ")/SKILL\\.md", "g"))) refs.push(match[1]);
    const invocation = new RegExp("(?:use|load|invoke|route|prefer|select|apply|调用|使用|加载|选择)(?:[^`\\n]{0,60})`(" + name + ")`", "gi");
    for (const match of line.matchAll(invocation)) refs.push(match[1]);
    const suffix = new RegExp("`(" + name + ")`\\s+(?:Skill|skill|技能)\\b", "g");
    for (const match of line.matchAll(suffix)) refs.push(match[1]);
    if (line.includes("->") || line.includes("→")) for (const match of line.matchAll(new RegExp("`(" + name + ")`", "g"))) refs.push(match[1]);
  }
  return [...new Set(refs)].filter((ref) => /^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$/.test(ref));
}
