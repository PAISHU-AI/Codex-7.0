#!/usr/bin/env node

import { diskSkills, queryTerms, scoreSkill } from "./skill-context-lib.mjs";

function option(args, flag) {
  const index = args.indexOf(flag);
  if (index < 0 || index + 1 >= args.length || args[index + 1].startsWith("--")) {
    throw new Error(`${flag} requires a value`);
  }
  return args[index + 1];
}

try {
  const args = process.argv.slice(2);
  const allowed = new Set(["--query", "--limit", "--compact"]);
  for (const arg of args.filter((item) => item.startsWith("--"))) {
    if (!allowed.has(arg)) throw new Error(`unsupported option: ${arg}`);
  }
  const query = option(args, "--query");
  const rawLimit = args.includes("--limit") ? option(args, "--limit") : "2";
  const limit = Number(rawLimit);
  if (!Number.isInteger(limit) || limit < 1 || limit > 5) throw new Error("--limit must be 1..5");
  const terms = queryTerms(query);
  if (!terms.length) throw new Error("--query needs a meaningful term");
  const candidates = diskSkills()
    .map((skill) => ({ ...skill, ...scoreSkill(skill, terms) }))
    .filter((skill) => skill.matched.length >= 2 || skill.matched.some((term) =>
      `${skill.name} ${skill.folder}`.toLowerCase().includes(term) ||
      (/^\p{Script=Han}{4,}$/u.test(term) && skill.description.includes(term))))
    .sort((a, b) => b.score - a.score || a.name.localeCompare(b.name))
    .slice(0, limit)
    .map(({ name, description, path, score, matched }) => ({
      name,
      description: args.includes("--compact") ? description.slice(0, 240) : description,
      description_truncated: args.includes("--compact") && description.length > 240,
      path,
      score,
      matched,
    }));
  const result = {
    status: "disk_candidates_only",
    catalog_scope: "user_managed_home_skills",
    candidates,
    host_discovery_verified: false,
    semantic_selection_verified: false,
    plugin_catalog_scanned: false,
    mutation_authority: false,
  };
  process.stdout.write(`${JSON.stringify(result, null, args.includes("--compact") ? 0 : 2)}\n`);
} catch (error) {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 2;
}
