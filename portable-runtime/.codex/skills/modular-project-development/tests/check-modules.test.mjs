import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import test from "node:test";

const SCRIPT = path.resolve(import.meta.dirname, "../scripts/check-modules.mjs");

function run(root, args, expected = 0) {
  const result = spawnSync(process.execPath, [SCRIPT, "--root", root, ...args, "--format", "json"], { encoding: "utf8" });
  assert.equal(result.status, expected, result.stderr || result.stdout);
  return JSON.parse(result.status === 2 ? result.stderr : result.stdout);
}

function tempProject() {
  return fs.mkdtempSync(path.join(os.tmpdir(), "paishu-modules-test-"));
}

function write(root, relative, content) {
  const target = path.join(root, relative);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, content);
}

test("baseline detects add modify delete and enforces physical line limit", () => {
  const root = tempProject();
  write(root, "src/a.js", "export const a = 1;\n");
  write(root, ".paishu-modules.json", JSON.stringify({ schema_version: "paishu-modules/v1", line_limit: 3, modules: [] }));
  const baseline = path.join(os.tmpdir(), `baseline-${path.basename(root)}.json`);
  run(root, ["--snapshot", baseline]);
  write(root, "src/a.js", "1\n2\n3\n4\n");
  write(root, "src/b.ts", "export const b = 2;\n");
  const result = run(root, ["--baseline", baseline], 1);
  assert.equal(result.change_count, 2);
  assert.match(result.errors.join("\n"), /exceeds limit 3/);
});

test("baseline rejects a snapshot bound to another root", () => {
  const first = tempProject(); const second = tempProject();
  write(first, "a.py", "x = 1\n"); write(second, "a.py", "x = 1\n");
  const baseline = path.join(os.tmpdir(), `baseline-${path.basename(first)}.json`);
  run(first, ["--snapshot", baseline]);
  const result = run(second, ["--baseline", baseline], 2);
  assert.match(result.error, /root binding mismatch/);
});

test("git changed includes rename deletion and untracked files", () => {
  const root = tempProject();
  spawnSync("git", ["init", "-q", root]);
  spawnSync("git", ["-C", root, "config", "user.email", "test@example.invalid"]);
  spawnSync("git", ["-C", root, "config", "user.name", "Test"]);
  write(root, "old.js", "export const old = 1;\n"); write(root, "delete.py", "x = 1\n");
  spawnSync("git", ["-C", root, "add", "."]); spawnSync("git", ["-C", root, "commit", "-qm", "base"]);
  fs.renameSync(path.join(root, "old.js"), path.join(root, "new.js"));
  fs.unlinkSync(path.join(root, "delete.py")); write(root, "untracked.rs", "fn main() {}\n");
  const result = run(root, ["--changed"]);
  assert.ok(result.files.some((item) => item.path === "new.js"));
  assert.ok(result.files.some((item) => item.path === "delete.py" && item.status === "D"));
  assert.ok(result.files.some((item) => item.path === "untracked.rs" && item.untracked));
});

test("require-modules blocks missing evidence and accepts a complete MODULE.md", () => {
  const root = tempProject();
  write(root, "src/orders/service.ts", "export const run = () => 1;\n");
  let result = run(root, ["--files", "src/orders/service.ts", "--require-modules"], 1);
  assert.match(result.errors.join("\n"), /no MODULE\.md/);
  write(root, "src/orders/MODULE.md", "# Orders\n\n## Responsibility\nOwn orders.\n\n## Public Interface\nservice.ts\n\n## Dependencies\nNone.\n\n## Validation\nUnit tests.\n");
  result = run(root, ["--files", "src/orders/service.ts", "--require-modules"]);
  assert.equal(result.ok, true);
  assert.equal(result.scope_complete, false);
});

test("registry validates dependency cycles and module validation evidence", () => {
  const root = tempProject();
  write(root, "src/a/index.ts", "export {};\n");
  write(root, ".paishu-modules.json", JSON.stringify({
    schema_version: "paishu-modules/v1",
    modules: [
      { id: "a", root: "src/a", dependencies: ["b"], validation: ["test a"] },
      { id: "b", root: "src/b", dependencies: ["a"], validation: [] },
    ],
  }));
  const result = run(root, ["--files", "src/a/index.ts", "--require-modules"], 1);
  assert.match(result.errors.join("\n"), /dependency cycle/);
  assert.match(result.errors.join("\n"), /module b has no validation evidence/);
});

test("registry rejects nested module roots", () => {
  const root = tempProject();
  write(root, "src/a/index.ts", "export {};\n");
  write(root, ".paishu-modules.json", JSON.stringify({
    schema_version: "paishu-modules/v1",
    modules: [
      { id: "a", root: "src/a", dependencies: [], validation: ["test a"] },
      { id: "nested", root: "src/a/nested", dependencies: [], validation: ["test nested"] },
    ],
  }));
  const result = run(root, ["--files", "src/a/index.ts", "--require-modules"], 1);
  assert.match(result.errors.join("\n"), /overlapping module roots/);
});

test("all mode is complete and inspects every self-maintained source", () => {
  const root = tempProject();
  write(root, "src/a.js", "export const a = 1;\n");
  write(root, "notes/readme.md", "not source\n");
  write(root, "00_RUNTIME_GOVERNANCE/audits/old.py", "ignored = True\n");
  const result = run(root, ["--all"]);
  assert.equal(result.scope_complete, true);
  assert.equal(result.mode, "all");
  assert.deepEqual(result.files.map((item) => item.path), ["src/a.js"]);
});
