import ast
import hashlib
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "candidate/portable-runtime/.codex/skills"
TESTING = CANDIDATE / "09-testing"
QA = CANDIDATE / "40-qa-pro"


def candidate_text() -> str:
    chunks = []
    for path in sorted(CANDIDATE.rglob("*")):
        if path.is_file():
            chunks.append(path.read_text(encoding="utf-8"))
    return "\n".join(chunks)


class CandidateContractTests(unittest.TestCase):
    def test_exact_two_skill_entrypoints(self):
        self.assertEqual(sorted(path.parent.name for path in CANDIDATE.rglob("SKILL.md")), ["09-testing", "40-qa-pro"])

    def test_frontmatter_names_descriptions_and_no_scaffold_placeholders(self):
        expected = {"09-testing": "testing", "40-qa-pro": "qa-pro"}
        for folder, name in expected.items():
            text = (CANDIDATE / folder / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"))
            frontmatter = text.split("---", 2)[1]
            self.assertIn(f"name: {name}", frontmatter)
            self.assertRegex(frontmatter, r"(?m)^description: .{40,}$")
            self.assertNotRegex(text, r"TODO|TBD|\[PLACEHOLDER\]")

    def test_testing_scope_and_case_lanes(self):
        text = (TESTING / "SKILL.md").read_text(encoding="utf-8")
        for term in ("framework", "normal", "error", "boundary", "regression", "contract seam", "coverage delta", "untestable"):
            self.assertIn(term, text.lower())
        self.assertIn("does not coordinate release readiness", text)

    def test_qa_scope_and_current_handoffs(self):
        text = (QA / "SKILL.md").read_text(encoding="utf-8")
        for target in ("e2e-testing", "webapp-testing-pro", "performance", "tdd-pro", "production-audit", "project-assistant", "testing"):
            self.assertIn(target, text)
        self.assertNotIn("production-readiness-pro", text)
        self.assertNotIn("project-sync-audit", text)

    def test_schema_is_valid_json_and_required_fields_match_helper(self):
        schema = json.loads((QA / "references/test-execution-receipt.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(set(schema["required"]), {
            "schema_version", "receipt_id", "scope", "selection", "dag", "batches",
            "commands", "results", "failure_clusters", "retries", "coverage_delta",
            "risk_gaps", "handoffs", "status", "residual_risk",
        })

    def test_verification_receipt_input_bindings_match_freeze_and_source(self):
        freeze = json.loads((ROOT / "evaluation/freeze-manifest.json").read_text(encoding="utf-8"))
        receipt = json.loads((ROOT / "receipts/verification-receipt.json").read_text(encoding="utf-8"))
        source = ROOT.parent / "uals-clean-room-capability-system-20260827/evidence/capability-matrix.json"
        source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
        expected = freeze["baseline"]["capability_matrix_sha256"]
        self.assertEqual(source_hash, expected)
        self.assertEqual(receipt["input_bindings"]["capability_matrix_sha256"], expected)

    def test_helper_has_no_execution_network_or_project_runtime_imports(self):
        helper = QA / "scripts/qa_planner.py"
        tree = ast.parse(helper.read_text(encoding="utf-8"))
        imported = set()
        called = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    called.add(node.func.id)
                elif isinstance(node.func, ast.Attribute):
                    called.add(node.func.attr)
        self.assertTrue(imported <= {"__future__", "argparse", "hashlib", "json", "re", "sys", "collections", "pathlib", "typing"})
        self.assertTrue({"run", "Popen", "system", "exec", "eval", "urlopen"}.isdisjoint(called))

    def test_no_project_runtime_fallback_is_self_contained(self):
        helper = (QA / "scripts/qa_planner.py").read_text(encoding="utf-8")
        self.assertNotIn("project_runtime", helper)
        self.assertNotIn("host_runtime", helper)
        result = qa_fallback_probe()
        self.assertEqual(result["selection_mode"], "absent_graph_fallback")
        self.assertEqual(result["selected_test_ids"], ["local_check"])

    def test_critical_contamination_controls_zero_hit(self):
        text = candidate_text()
        lower = text.lower()
        forbidden_literals = [
            "package.json", "npm", "node runtime", "node.js", ".js\"", ".js'",
            "learner", "educator", "student", "class membership", "xapi", "lrs",
            "minors education", "efficacy", "paishu-neutral-capability-runtime",
            "provider adapter", "provider schema", "provider endpoint",
        ]
        self.assertEqual([term for term in forbidden_literals if term in lower], [])
        self.assertIsNone(re.search(r"/Users/|[A-Za-z]:\\\\", text))

    def test_no_provider_or_command_invocation_claim(self):
        lower = candidate_text().lower()
        self.assertIn("never invokes a model", lower)
        self.assertIn("commands are inert", lower)


if __name__ == "__main__":
    unittest.main()


def qa_fallback_probe():
    import importlib.util

    helper = QA / "scripts/qa_planner.py"
    spec = importlib.util.spec_from_file_location("qa_planner_fallback", helper)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module.select_impact(
        ["module"],
        [{"id": "local_check", "covers": ["module"], "kind": "local"}],
        None,
    )
