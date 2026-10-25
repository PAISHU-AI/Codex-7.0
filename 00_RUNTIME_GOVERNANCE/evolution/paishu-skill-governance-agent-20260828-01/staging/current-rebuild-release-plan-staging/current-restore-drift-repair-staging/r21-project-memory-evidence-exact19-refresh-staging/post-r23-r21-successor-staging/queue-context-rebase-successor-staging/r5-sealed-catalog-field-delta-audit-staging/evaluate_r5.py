#!/usr/bin/env python3
"""Deterministic, read-only evaluator for the exact two sealed catalogs."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import stat
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[10]
HERE = Path(__file__).resolve().parent
ALLOWED_PREFIXES = (
    "portable-runtime/.codex/agents/paishu-ceo-agent",
    "00_RUNTIME_GOVERNANCE/queues",
    "00_RUNTIME_GOVERNANCE/audits",
    "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent",
    "00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r3-full-validator-fixture-reconciliation-staging",
    "00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r4-sealed-legacy-catalog-reconstruction-staging",
)
SEALED = {
    "legacy": "8874382b127ff41549d5837b01ad66b8643d65876945dab10ea6f261b123dd7b",
    "previous": "e19c155cf199619ed7b28570fb0c061ad95bcb5b56523acdc051ad42b3b133f9",
}
POLICY = {
    "allowlist": sorted(SEALED.values()),
    "dynamic_guessing": False,
    "queue_content_inference": False,
    "brute_force": False,
    "mutation_authority": False,
    "raw_catalog_content_included": False,
}


class AuditError(Exception):
    pass


def strict_json(path: Path):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise AuditError("duplicate_key")
            out[key] = value
        return out
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)
    except AuditError:
        raise
    except Exception as exc:
        raise AuditError("invalid_json") from exc


def canonical(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def value_hash(value) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def value_type(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, list):
        return "array"
    return "object"


def escape(value) -> str:
    return str(value).replace("~", "~0").replace("/", "~1")


def recursive_delta(old, new, old_pointer: str, new_pointer: str):
    result = []
    if type(old) is not type(new):
        return [{"old_pointer": old_pointer, "new_pointer": new_pointer,
                 "change_class": "type_changed", "old_type": value_type(old),
                 "new_type": value_type(new), "old_sha256": value_hash(old),
                 "new_sha256": value_hash(new)}]
    if isinstance(old, dict):
        for key in sorted(set(old) | set(new)):
            op = old_pointer + "/" + escape(key)
            np = new_pointer + "/" + escape(key)
            if key not in old:
                result.append({"old_pointer": None, "new_pointer": np,
                               "change_class": "added", "old_type": "absent",
                               "new_type": value_type(new[key]), "old_sha256": None,
                               "new_sha256": value_hash(new[key])})
            elif key not in new:
                result.append({"old_pointer": op, "new_pointer": None,
                               "change_class": "removed", "old_type": value_type(old[key]),
                               "new_type": "absent", "old_sha256": value_hash(old[key]),
                               "new_sha256": None})
            else:
                result.extend(recursive_delta(old[key], new[key], op, np))
    elif isinstance(old, list) and old != new:
        result.append({"old_pointer": old_pointer, "new_pointer": new_pointer,
                       "change_class": "array_changed", "old_type": "array",
                       "new_type": "array", "old_sha256": value_hash(old),
                       "new_sha256": value_hash(new), "old_count": len(old),
                       "new_count": len(new), "order_preserved": old == new})
    elif old != new:
        result.append({"old_pointer": old_pointer, "new_pointer": new_pointer,
                       "change_class": "value_changed", "old_type": value_type(old),
                       "new_type": value_type(new), "old_sha256": value_hash(old),
                       "new_sha256": value_hash(new)})
    return result


def semantic_delta(old, new):
    result = []
    for key in sorted((set(old) - {"tasks"}) | (set(new) - {"tasks"})):
        if key not in old:
            result.append({"old_pointer": None, "new_pointer": "/" + escape(key),
                           "change_class": "added", "old_type": "absent",
                           "new_type": value_type(new[key]), "old_sha256": None,
                           "new_sha256": value_hash(new[key])})
        elif key not in new:
            result.append({"old_pointer": "/" + escape(key), "new_pointer": None,
                           "change_class": "removed", "old_type": value_type(old[key]),
                           "new_type": "absent", "old_sha256": value_hash(old[key]),
                           "new_sha256": None})
        else:
            result.extend(recursive_delta(old[key], new[key], "/" + escape(key), "/" + escape(key)))
    old_tasks, new_tasks = old["tasks"], new["tasks"]
    old_index = {item["id"]: (index, item) for index, item in enumerate(old_tasks)}
    new_index = {item["id"]: (index, item) for index, item in enumerate(new_tasks)}
    result.append({"old_pointer": "/tasks", "new_pointer": "/tasks",
                   "change_class": "ordered_set_changed", "old_type": "array",
                   "new_type": "array", "old_sha256": value_hash([x["id"] for x in old_tasks]),
                   "new_sha256": value_hash([x["id"] for x in new_tasks]),
                   "old_count": len(old_tasks), "new_count": len(new_tasks),
                   "common_order_preserved":
                       [x["id"] for x in old_tasks if x["id"] in new_index]
                       == [x["id"] for x in new_tasks if x["id"] in old_index]})
    for task_id in sorted(set(old_index) | set(new_index)):
        if task_id not in old_index:
            index, item = new_index[task_id]
            result.append({"old_pointer": None, "new_pointer": f"/tasks/{index}",
                           "change_class": "task_added", "old_type": "absent",
                           "new_type": "object", "old_sha256": None,
                           "new_sha256": value_hash(item)})
        elif task_id not in new_index:
            index, item = old_index[task_id]
            result.append({"old_pointer": f"/tasks/{index}", "new_pointer": None,
                           "change_class": "task_removed", "old_type": "object",
                           "new_type": "absent", "old_sha256": value_hash(item),
                           "new_sha256": None})
        else:
            oi, old_item = old_index[task_id]
            ni, new_item = new_index[task_id]
            result.extend(recursive_delta(old_item, new_item, f"/tasks/{oi}", f"/tasks/{ni}"))
    return sorted(result, key=lambda row: ((row.get("old_pointer") or "~"),
                                           (row.get("new_pointer") or "~"),
                                           row["change_class"]))


def check_source(binding, allowed_roots=None):
    path_text = binding["path"]
    if "\x00" in path_text or ".." in Path(path_text).parts:
        raise AuditError("path_boundary")
    path = ROOT / path_text if not Path(path_text).is_absolute() else Path(path_text)
    roots = [ROOT / prefix for prefix in ALLOWED_PREFIXES] if allowed_roots is None else allowed_roots
    resolved = path.resolve(strict=False)
    if not any(resolved == root.resolve() or root.resolve() in resolved.parents for root in roots):
        raise AuditError("path_boundary")
    try:
        resolved = path.resolve(strict=True)
    except FileNotFoundError as exc:
        raise AuditError("source_missing") from exc
    if path.is_symlink():
        raise AuditError("source_symlink")
    metadata = path.lstat()
    if not stat.S_ISREG(metadata.st_mode):
        raise AuditError("source_type")
    if metadata.st_nlink != 1:
        raise AuditError("source_hardlink")
    if stat.S_IMODE(metadata.st_mode) != binding["mode"]:
        raise AuditError("source_mode")
    if metadata.st_size != binding["size"]:
        raise AuditError("source_size")
    if file_hash(path) != binding["sha256"]:
        raise AuditError("source_hash")
    return path


def validate_policy(policy):
    if set(policy) != set(POLICY):
        raise AuditError("policy_fields")
    if policy != POLICY:
        if policy.get("dynamic_guessing"):
            raise AuditError("dynamic_guessing")
        if policy.get("queue_content_inference"):
            raise AuditError("queue_inference")
        if policy.get("brute_force"):
            raise AuditError("brute_force")
        if policy.get("mutation_authority"):
            raise AuditError("mutation_authority")
        if policy.get("raw_catalog_content_included"):
            raise AuditError("raw_catalog")
        raise AuditError("digest_allowlist")


def validate_packet(bindings, manifest, policy=POLICY):
    validate_policy(policy)
    if set(bindings["sources"]) != {"legacy", "previous", "current"}:
        raise AuditError("source_binding_set")
    paths = {name: check_source(binding) for name, binding in bindings["sources"].items()}
    if bindings["sources"]["legacy"]["sha256"] != SEALED["legacy"]:
        raise AuditError("legacy_binding")
    if bindings["sources"]["previous"]["sha256"] != SEALED["previous"]:
        raise AuditError("previous_binding")
    objects = {name: strict_json(path) for name, path in paths.items()}
    expected = {
        "legacy_to_current": semantic_delta(objects["legacy"], objects["current"]),
        "previous_to_current": semantic_delta(objects["previous"], objects["current"]),
    }
    for name, entries in expected.items():
        frozen = manifest["comparisons"][name]
        if frozen["entries"] != entries:
            raise AuditError("delta_manifest")
        if frozen["entry_count"] != len(entries):
            raise AuditError("delta_count")
        if frozen["delta_digest"] != value_hash(entries):
            raise AuditError("delta_digest")
    return expected


def expect_error(call, code):
    try:
        call()
    except AuditError as exc:
        if str(exc) != code:
            raise AssertionError(f"expected {code}, observed {exc}") from exc
        return code
    raise AssertionError(f"expected {code}")


def altered(source, mutate):
    value = copy.deepcopy(source)
    mutate(value)
    return value


def run_case(case, bindings, manifest):
    action = case["action"]
    if action == "validate_complete":
        expected = validate_packet(bindings, manifest)
        return f"validated:{len(expected['legacy_to_current'])}+{len(expected['previous_to_current'])}"
    if action in {"legacy_digest", "previous_digest", "current_digest"}:
        name = action.removesuffix("_digest")
        path = check_source(bindings["sources"][name])
        assert file_hash(path) == bindings["sources"][name]["sha256"]
        return f"raw_digest:{name}:match"
    if action == "delta_recompute":
        expected = validate_packet(bindings, manifest)
        return "delta_digests:" + ":".join(value_hash(expected[k]) for k in sorted(expected))
    if action == "replica_corroboration":
        assert bindings["sources"]["legacy"]["matching_copy_count"] == 77
        assert bindings["sources"]["previous"]["matching_copy_count"] == 44
        return "matching_copies:77+44"
    if action == "strict_json":
        for binding in bindings["sources"].values():
            strict_json(check_source(binding))
        return "strict_json:3"
    if action == "deterministic_recompute":
        first = validate_packet(bindings, manifest)
        second = validate_packet(bindings, manifest)
        assert canonical(first) == canonical(second)
        return "recompute:byte_identical"
    if action == "unknown_digest":
        policy = altered(POLICY, lambda x: x["allowlist"].append("0" * 64))
        return expect_error(lambda: validate_policy(policy), "digest_allowlist")
    if action in {"legacy_binding_hash", "previous_binding_hash", "current_binding_hash"}:
        name = action.split("_binding_hash")[0]
        changed = altered(bindings, lambda x: x["sources"][name].__setitem__("sha256", "0" * 64))
        expected = {"legacy": "source_hash", "previous": "source_hash", "current": "source_hash"}[name]
        return expect_error(lambda: validate_packet(changed, manifest), expected)
    if action == "missing_binding":
        changed = altered(bindings, lambda x: x["sources"].pop("legacy"))
        return expect_error(lambda: validate_packet(changed, manifest), "source_binding_set")
    if action == "extra_binding":
        changed = altered(bindings, lambda x: x["sources"].__setitem__("extra", copy.deepcopy(x["sources"]["legacy"])))
        return expect_error(lambda: validate_packet(changed, manifest), "source_binding_set")
    manifest_mutations = {
        "delta_omission": lambda x: x["comparisons"]["legacy_to_current"]["entries"].pop(),
        "delta_extra": lambda x: x["comparisons"]["legacy_to_current"]["entries"].append({}),
        "pointer_tamper": lambda x: x["comparisons"]["legacy_to_current"]["entries"][0].__setitem__("new_pointer", "/wrong"),
        "old_hash_tamper": lambda x: x["comparisons"]["legacy_to_current"]["entries"][0].__setitem__("old_sha256", "0" * 64),
        "new_hash_tamper": lambda x: x["comparisons"]["legacy_to_current"]["entries"][0].__setitem__("new_sha256", "0" * 64),
        "type_tamper": lambda x: x["comparisons"]["legacy_to_current"]["entries"][0].__setitem__("new_type", "number"),
        "count_tamper": lambda x: x["comparisons"]["legacy_to_current"].__setitem__("entry_count", 99),
        "order_tamper": lambda x: x["comparisons"]["legacy_to_current"]["entries"][2].__setitem__("common_order_preserved", False),
    }
    if action in manifest_mutations:
        changed = altered(manifest, manifest_mutations[action])
        code = "delta_count" if action == "count_tamper" else "delta_manifest"
        return expect_error(lambda: validate_packet(bindings, changed), code)
    if action in {"legacy_source_drift", "previous_source_drift", "current_source_drift",
                  "source_symlink", "source_hardlink", "source_mode"}:
        source_name = action.split("_source_drift")[0] if action.endswith("_source_drift") else "legacy"
        original = ROOT / bindings["sources"][source_name]["path"]
        with tempfile.TemporaryDirectory() as td:
            temporary_root = Path(td)
            target = temporary_root / "catalog.json"
            target.write_bytes(original.read_bytes())
            target.chmod(0o644)
            binding = copy.deepcopy(bindings["sources"][source_name])
            binding["path"] = str(target)
            if action.endswith("_source_drift"):
                target.write_bytes(target.read_bytes() + b"\n")
                code = "source_size"
            elif action == "source_symlink":
                link = temporary_root / "link.json"
                link.symlink_to(target)
                binding["path"] = str(link)
                code = "source_symlink"
            elif action == "source_hardlink":
                link = temporary_root / "hard.json"
                os.link(target, link)
                binding["path"] = str(link)
                code = "source_hardlink"
            else:
                target.chmod(0o600)
                code = "source_mode"
            return expect_error(lambda: check_source(binding, [temporary_root]), code)
    policy_actions = {
        "dynamic_guessing": ("dynamic_guessing", True, "dynamic_guessing"),
        "queue_inference": ("queue_content_inference", True, "queue_inference"),
        "wide_allowlist": ("allowlist", sorted(SEALED.values()) + ["f" * 64], "digest_allowlist"),
        "raw_field": ("raw_catalog_content_included", True, "raw_catalog"),
        "mutation_true": ("mutation_authority", True, "mutation_authority"),
        "brute_force": ("brute_force", True, "brute_force"),
    }
    if action in policy_actions:
        key, value, code = policy_actions[action]
        policy = altered(POLICY, lambda x: x.__setitem__(key, value))
        return expect_error(lambda: validate_policy(policy), code)
    if action in {"path_escape", "live_path", "current_path", "memory_path"}:
        paths = {"path_escape": "../outside.json", "live_path": "/Users/hinchamtsang/.codex/agents/x.json",
                 "current_path": "/tmp/Current/x.json", "memory_path": "/Users/hinchamtsang/.codex/memories/x.json"}
        binding = altered(bindings["sources"]["legacy"], lambda x: x.__setitem__("path", paths[action]))
        return expect_error(lambda: check_source(binding), "path_boundary")
    if action in {"secret_field", "candidate_field"}:
        policy = altered(POLICY, lambda x: x.__setitem__(action, True))
        return expect_error(lambda: validate_policy(policy), "policy_fields")
    raise AssertionError(f"unmapped action: {action}")


def main():
    cases = strict_json(HERE / "FROZEN-CASES.json")["cases"]
    bindings = strict_json(HERE / "SOURCE-BINDINGS.json")
    manifest = strict_json(HERE / "FIELD-DELTA-MANIFEST.json")
    if len(cases) != 40 or len({case["id"] for case in cases}) != 40:
        raise SystemExit("case_mapping")
    results = []
    for case in cases:
        evidence = run_case(case, bindings, manifest)
        results.append({"id": case["id"], "category": case["category"],
                        "action": case["action"], "executed": True,
                        "status": "PASS", "evidence": evidence})
    counts = Counter(item["category"] for item in results)
    output = {"schema_version": "paishu-ceo-agent/sealed-catalog-delta-run-v1",
              "case_counts": {"positive": counts["positive"], "negative": counts["negative"],
                              "adversarial": counts["adversarial"], "total": len(results)},
              "all_passed": all(item["status"] == "PASS" for item in results),
              "mapping_exact": [item["id"] for item in results] == [item["id"] for item in cases],
              "results": results}
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
