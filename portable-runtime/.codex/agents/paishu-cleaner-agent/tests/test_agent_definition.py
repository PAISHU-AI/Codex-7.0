from __future__ import annotations

import ast
import tomllib
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
AGENTS_ROOT = AGENT_ROOT.parent
TOML_PATH = AGENTS_ROOT / "paishu-cleaner-agent.toml"


class AgentDefinitionTests(unittest.TestCase):
    def test_toml_is_bounded_read_only_custom_agent(self) -> None:
        data = tomllib.loads(TOML_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["name"], "paishu-cleaner-agent")
        self.assertIn("清洁师", data["description"])
        self.assertIsInstance(data["developer_instructions"], str)
        self.assertEqual(data["sandbox_mode"], "read-only")
        self.assertEqual(data["approval_policy"], "on-request")
        self.assertEqual(data["approvals_reviewer"], "user")
        self.assertLessEqual(data["agents"]["max_threads"], 2)
        self.assertLessEqual(data["agents"]["max_depth"], 1)
        self.assertLessEqual(data["agents"]["job_max_runtime_seconds"], 600)
        self.assertNotIn("model", data)
        self.assertNotIn("skills", data)
        self.assertNotIn("mcp_servers", data)
        self.assertTrue(all(candidate.isascii() for candidate in data["nickname_candidates"]))
        self.assertIn("清洁师Agent", data["developer_instructions"])
        self.assertIn(
            "P1 is grouped\nconsolidation or move preview only",
            data["developer_instructions"],
        )
        self.assertIn("P0-P4 are cleanup priority classes only", data["developer_instructions"])
        self.assertIn("P4 is protected/prohibited/preserve and never actionable", data["developer_instructions"])
        self.assertIn("AUDIT_HIGH_RISK", data["developer_instructions"])
        self.assertIn("REVIEW_HIGH_RISK_SELECTION", data["developer_instructions"])
        self.assertIn("mutation_authority=false", data["developer_instructions"])
        self.assertNotIn(
            "unless a separate grouped quarantine plan",
            data["developer_instructions"],
        )

    def test_runtime_requires_scan_and_priority_gates(self) -> None:
        text = (AGENT_ROOT / "AGENT_RUNTIME.md").read_text(encoding="utf-8")
        contract = (AGENT_ROOT / "contracts" / "cleanup-safety-contract.md").read_text(
            encoding="utf-8"
        )
        high_risk_contract = (
            AGENT_ROOT / "contracts" / "high-risk-audit-contract.md"
        ).read_text(encoding="utf-8")
        combined = text + contract + high_risk_contract
        for literal in (
            "CLEANER_SCOPE_V1",
            "CEO_SCOPE_V1",
            "S1_FAST",
            "S2_DEEP",
            "deep_scan_queue",
            "paishu-cleaner/scan-report-v2",
            "paishu-cleaner/p0-plan-v2",
            "paishu-cleaner/item-id-v2",
            "Session ID",
            "Batch ID",
            "Zone ID",
            "SCAN",
            "APPLY_P0",
            "APPLY_P1",
            "REVIEW_P2",
            "DELETE-P0:<run_id>:<plan_sha256>",
            "P3",
            "P4",
            ".env.example",
            "symlink",
            "hard link",
            "foreground",
            "conditional inode-bound",
            "zero mutation",
            "AUDIT_HIGH_RISK",
            "REVIEW_HIGH_RISK_SELECTION",
            "paishu-cleaner/high-risk-review-intake-v1",
            "【PAISHU 高风险治理资产选择单 v1】",
            "mutation_authority=false",
            "outside P0-P4",
            "review intake",
            "no delete",
            "no move",
            "Live",
            "Current",
        ):
            self.assertIn(literal, combined)
        self.assertIn("no shipped P1 apply", combined)
        self.assertIn("P0-P4 are cleanup priority classes only", combined)
        self.assertIn("None is an A0-A4 action class", combined)
        self.assertNotIn("future P1 apply", combined)
        self.assertNotIn("future apply must", combined)

    def test_shipped_engine_contains_no_path_mutation_primitive(self) -> None:
        scripts_root = AGENT_ROOT / "scripts"
        sources = [
            (scripts_root / "cleanup_engine.py").read_text(encoding="utf-8"),
            *(path.read_text(encoding="utf-8") for path in sorted(
                (scripts_root / "cleanup_engine_parts").glob("part_*.py")
            )),
        ]
        source = "\n".join(sources)
        tree = ast.parse(source)
        forbidden = {
            ("os", "unlink"),
            ("os", "remove"),
            ("os", "rmdir"),
            ("os", "rename"),
            ("os", "replace"),
            ("os", "mkdir"),
            ("os", "makedirs"),
            ("shutil", "rmtree"),
            ("shutil", "move"),
        }
        module_aliases: dict[str, str] = {}
        callable_aliases: dict[str, tuple[str, str]] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in {"os", "shutil"}:
                        module_aliases[alias.asname or alias.name] = alias.name
            elif isinstance(node, ast.ImportFrom) and node.module in {"os", "shutil"}:
                for alias in node.names:
                    callable_aliases[alias.asname or alias.name] = (
                        node.module,
                        alias.name,
                    )

        def resolve_callable(node: ast.AST) -> tuple[str, str] | None:
            if isinstance(node, ast.Name):
                return callable_aliases.get(node.id)
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id in module_aliases
            ):
                return module_aliases[node.value.id], node.attr
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "getattr"
                and len(node.args) >= 2
                and isinstance(node.args[0], ast.Name)
                and node.args[0].id in module_aliases
                and isinstance(node.args[1], ast.Constant)
                and isinstance(node.args[1].value, str)
            ):
                return module_aliases[node.args[0].id], node.args[1].value
            return None

        # Resolve simple assignment aliases such as `deleter = os.remove` and
        # chained aliases. This closes the easy escape around string matching.
        changed = True
        while changed:
            changed = False
            for node in ast.walk(tree):
                if not isinstance(node, (ast.Assign, ast.AnnAssign)):
                    continue
                value = node.value
                resolved = resolve_callable(value) if value is not None else None
                if resolved is None:
                    continue
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for target in targets:
                    if isinstance(target, ast.Name) and callable_aliases.get(target.id) != resolved:
                        callable_aliases[target.id] = resolved
                        changed = True

        violations: list[str] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            resolved = resolve_callable(node.func)
            if resolved in forbidden:
                violations.append(f"{resolved[0]}.{resolved[1]}@{node.lineno}")
            if isinstance(node.func, ast.Attribute) and node.func.attr in {
                "unlink",
                "rmdir",
                "rename",
            }:
                violations.append(f"method.{node.func.attr}@{node.lineno}")
        guarded = next(
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "_delete_manifest"
        )
        self.assertTrue(violations)
        self.assertTrue(
            all(
                guarded.lineno <= int(item.rsplit("@", 1)[1]) <= guarded.end_lineno
                for item in violations
            )
        )

        create_sites: list[str] = []
        for node in tree.body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            flags = {
                child.attr
                for child in ast.walk(node)
                if isinstance(child, ast.Attribute)
                and isinstance(child.value, ast.Name)
                and module_aliases.get(child.value.id) == "os"
                and child.attr in {"O_CREAT", "O_EXCL"}
            }
            if flags:
                self.assertEqual(flags, {"O_CREAT", "O_EXCL"})
                create_sites.append(node.name)
        self.assertEqual(create_sites, ["_reserve_output"])

    def test_every_cleaner_script_has_zero_runtime_path_mutation_calls(self) -> None:
        scripts = sorted((AGENT_ROOT / "scripts").glob("*.py"))
        self.assertEqual(
            {path.name for path in scripts},
            {
                "cleanup_engine.py",
                "high_risk_audit.py",
                "high_risk_audit_support.py",
                "python_cache_directory.py",
                "routing_policy.py",
            },
        )
        forbidden_modules = {
            "os": {
                "unlink",
                "remove",
                "rmdir",
                "rename",
                "replace",
                "mkdir",
                "makedirs",
            },
            "shutil": {"rmtree", "move", "copy", "copy2", "copytree"},
        }
        forbidden_methods = {"unlink", "rmdir", "rename", "mkdir"}

        for script in scripts:
            source = script.read_text(encoding="utf-8")
            if script.name == "cleanup_engine.py":
                source += "\n" + "\n".join(
                    path.read_text(encoding="utf-8")
                    for path in sorted(
                        (script.parent / "cleanup_engine_parts").glob("part_*.py")
                    )
                )
            tree = ast.parse(source, filename=str(script))
            module_aliases: dict[str, str] = {}
            callable_aliases: dict[str, tuple[str, str]] = {}
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name in forbidden_modules:
                            module_aliases[alias.asname or alias.name] = alias.name
                elif (
                    isinstance(node, ast.ImportFrom)
                    and node.module in forbidden_modules
                ):
                    for alias in node.names:
                        callable_aliases[alias.asname or alias.name] = (
                            node.module,
                            alias.name,
                        )

            def resolve(node: ast.AST) -> tuple[str, str] | None:
                if isinstance(node, ast.Name):
                    return callable_aliases.get(node.id)
                if (
                    isinstance(node, ast.Attribute)
                    and isinstance(node.value, ast.Name)
                    and node.value.id in module_aliases
                ):
                    return module_aliases[node.value.id], node.attr
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id == "getattr"
                    and len(node.args) >= 2
                    and isinstance(node.args[0], ast.Name)
                    and node.args[0].id in module_aliases
                    and isinstance(node.args[1], ast.Constant)
                    and isinstance(node.args[1].value, str)
                ):
                    return module_aliases[node.args[0].id], node.args[1].value
                return None

            changed = True
            while changed:
                changed = False
                for node in ast.walk(tree):
                    if not isinstance(node, (ast.Assign, ast.AnnAssign)):
                        continue
                    resolved = resolve(node.value) if node.value is not None else None
                    if resolved is None:
                        continue
                    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                    for target in targets:
                        if (
                            isinstance(target, ast.Name)
                            and callable_aliases.get(target.id) != resolved
                        ):
                            callable_aliases[target.id] = resolved
                            changed = True

            violations: list[str] = []
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                resolved = resolve(node.func)
                if (
                    resolved is not None
                    and resolved[0] in forbidden_modules
                    and resolved[1] in forbidden_modules[resolved[0]]
                ):
                    violations.append(f"{resolved[0]}.{resolved[1]}@{node.lineno}")
                if (
                    isinstance(node.func, ast.Attribute)
                    and node.func.attr in forbidden_methods
                ):
                    violations.append(f"method.{node.func.attr}@{node.lineno}")
            allowed_function = {
                "cleanup_engine.py": "_delete_manifest",
                "python_cache_directory.py": "apply_exact",
            }.get(script.name)
            if allowed_function is None:
                self.assertEqual(violations, [], script.name)
                continue
            guarded = next(
                node
                for node in tree.body
                if isinstance(node, ast.FunctionDef) and node.name == allowed_function
            )
            self.assertTrue(violations, script.name)
            self.assertTrue(
                all(
                    guarded.lineno <= int(item.rsplit("@", 1)[1]) <= guarded.end_lineno
                    for item in violations
                ),
                script.name,
            )

    def test_copyback_parser_has_no_delete_move_build_or_sync_execution_surface(self) -> None:
        tree = ast.parse(
            (AGENT_ROOT / "scripts" / "high_risk_audit.py").read_text(
                encoding="utf-8"
            )
        )
        parser_functions = [
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name in {"parse_selection", "_parse_selection_impl"}
        ]
        self.assertEqual(
            {node.name for node in parser_functions},
            {"parse_selection", "_parse_selection_impl"},
        )
        forbidden_call_names = {
            "delete",
            "unlink",
            "remove",
            "rmdir",
            "move",
            "rename",
            "replace",
            "mkdir",
            "makedirs",
            "build",
            "sync",
            "_write_output",
        }
        violations: list[str] = []
        for parser_function in parser_functions:
            for node in ast.walk(parser_function):
                if not isinstance(node, ast.Call):
                    continue
                if isinstance(node.func, ast.Name) and node.func.id in forbidden_call_names:
                    violations.append(f"{node.func.id}@{node.lineno}")
                if isinstance(node.func, ast.Attribute) and node.func.attr in forbidden_call_names:
                    violations.append(f"{node.func.attr}@{node.lineno}")
        self.assertEqual(violations, [])

    def test_agent_package_is_not_a_skill(self) -> None:
        self.assertFalse(any(AGENT_ROOT.rglob("SKILL.md")))


if __name__ == "__main__":
    unittest.main()
