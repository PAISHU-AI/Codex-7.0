#!/usr/bin/env node

import { diskSkills, sourceAlias } from "./skill-context-lib.mjs";

try {
  const args = process.argv.slice(2);
  if (args.length !== 2 || args[0] !== "--name" || !args[1] || args[1].startsWith("--")) {
    throw new Error("usage: resolve-skill.mjs --name <declared-name>");
  }
  const declaredName = args[1];
  const canonicalName = sourceAlias(declaredName) || declaredName;
  const matches = diskSkills().filter((skill) => skill.name === canonicalName || skill.folder === canonicalName);
  if (matches.length > 1) throw new Error(`ambiguous disk skill name: ${canonicalName}`);
  const result = {
    status: matches.length ? "resolved_on_disk" : "missing_on_disk",
    catalog_scope: "user_managed_home_skills",
    declared_name: declaredName,
    canonical_name: canonicalName,
    skill: matches[0] || null,
    host_discovery_verified: false,
    plugin_catalog_scanned: false,
    invocation_authority: false,
    mutation_authority: false,
  };
  process.stdout.write(`${JSON.stringify(result)}\n`);
} catch (error) {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 2;
}
