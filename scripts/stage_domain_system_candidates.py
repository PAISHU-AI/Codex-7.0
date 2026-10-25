#!/usr/bin/env python3
"""Stage PAISHU domain-system A2 source candidates before installation review."""

from __future__ import annotations

import argparse
import json
import shutil
import textwrap
from pathlib import Path


AUDIT_ROOT = Path("00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721")
EVOLUTION_ROOT = Path("00_RUNTIME_GOVERNANCE/evolution")
MATRIX_PATH = AUDIT_ROOT / "skill-domain-system-matrix.json"
DATE_TAG = "20260721"

COMMON_BOUNDARIES = [
    "CEO_SCOPE_V1",
    "CLEANER_SCOPE_V1",
    "GOVERNANCE_MASTER_SCOPE_V1",
    "GPT_IMAGE_VISUAL_ENGINE",
    "PROVIDER_ADAPTERS",
    "PERMISSION_MUTATION",
    "DELETION",
    "DEPLOYMENT",
    "QUEUE_CREATION",
    "A3_A4_APPROVAL",
    "PORTABLE_LIVE_CURRENT_MUTATION",
    "FINAL_OWNER_CAPTURE",
]


CANDIDATES = {
    "paishu-knowledge-research-system": {
        "system": "PAISHU Knowledge Research System",
        "short": "knowledge-research",
        "description": (
            "Explicit-only PAISHU Knowledge Research System support engine. It coordinates "
            "local knowledge, research evidence, RAG/retrieval readiness, vector source "
            "parity, training/courseware knowledge, and structured text extraction boundaries."
        ),
        "domain_groups": [
            ("local_knowledge_governance", "knowledge-owner", ["knowledge-base-architect", "paishu-knowledge-pipeline"]),
            ("research_evidence", "research-owner", ["iterative-retrieval", "research-whitepaper-writer", "content-evidence-auditor"]),
            ("rag_vector_readiness", "retrieval-owner", ["paishu-vector-knowledge-service", "vector-retrieval-workbench"]),
            ("structured_text_extraction", "structured-data-owner", ["regex-vs-llm-structured-text", "structured-output-workbench"]),
            ("training_courseware_knowledge", "courseware-owner", ["ai-training-courseware-expert", "knowledge-alchemist"]),
        ],
        "final_owner": "knowledge-base-architect",
        "support_owners": ["iterative-retrieval", "paishu-vector-knowledge-service", "regex-vs-llm-structured-text"],
        "task_slices": [
            ("source inventory and category map", "knowledge-base-architect", "record source hashes and knowledge categories"),
            ("research evidence packet", "iterative-retrieval", "label freshness, contradictions, and unsupported claims"),
            ("retrieval readiness", "paishu-vector-knowledge-service", "check parity without vector mutation"),
        ],
        "forbidden_actions": [
            "silent ingestion",
            "vector publish or mutation",
            "source deletion",
            "provider ingestion",
            "permission mutation",
            "Portable/Live/Current mutation",
        ],
        "validation_gates": ["source hash review", "domain eval validator", "portable runtime audit"],
        "stop_conditions": ["provider authentication required", "vector publish requested", "CEO_SCOPE_V1 match"],
    },
    "paishu-commerce-growth-system": {
        "system": "PAISHU Commerce Growth System",
        "short": "commerce-growth",
        "description": (
            "Explicit-only PAISHU Commerce Growth System support engine. It coordinates "
            "ecommerce six-blades, commerce operations, PDP/CRO, product data feed, local "
            "business analysis, and sales-growth handoff boundaries."
        ),
        "domain_groups": [
            ("ecommerce_six_blades", "commerce-owner", ["extract-ecommerce-review-pains", "forge-ecommerce-hook-scripts"]),
            ("commerce_operations", "operations-owner", ["commerce-operations-workbench", "operations-growth-commander"]),
            ("pdp_cro_feed", "growth-owner", ["pdp-cro-audit", "product-data-feed-optimization"]),
            ("business_finance_analysis", "spreadsheet-owner", ["budget-forecasting", "cashflow-reporting", "financial-statement-analysis"]),
            ("sales_content_handoffs", "content-handoff-owner", ["acquisition-copy-script-deconstructor", "ecommerce-content-factory"]),
        ],
        "final_owner": "commerce-operations-workbench",
        "support_owners": ["extract-ecommerce-review-pains", "pdp-cro-audit", "budget-forecasting"],
        "task_slices": [
            ("review pain and angle map", "extract-ecommerce-review-pains", "extract customer objections without publishing content"),
            ("PDP and feed blockers", "pdp-cro-audit", "identify local optimization issues without remote store edits"),
            ("sales-growth handoff", "ecommerce-content-factory", "handoff copy/image constraints to content owners"),
        ],
        "forbidden_actions": [
            "remote store action",
            "ad spend or budget mutation",
            "financial or legal advice",
            "provider authentication",
            "permission mutation",
            "Portable/Live/Current mutation",
        ],
        "validation_gates": ["commerce boundary eval", "content/image handoff check", "portable runtime audit"],
        "stop_conditions": ["remote provider login required", "ad spend requested", "licensed advice requested"],
    },
    "paishu-risk-compliance-system": {
        "system": "PAISHU Risk Compliance System",
        "short": "risk-compliance",
        "description": (
            "Explicit-only PAISHU Risk Compliance System support engine. It coordinates "
            "security review, threat modeling, policy/legal evidence, records lifecycle, "
            "e-signature readiness, content-claim substantiation, and permission/risk gates."
        ),
        "domain_groups": [
            ("security_review", "security-owner", ["security-review-pro", "security-threat-model"]),
            ("policy_legal_evidence", "policy-owner", ["enterprise-legal-advisor", "policy-drafting-expert"]),
            ("records_lifecycle", "records-owner", ["document-records-lifecycle-governor", "e-signature-workflow-operator"]),
            ("content_claim_risk", "content-risk-owner", ["paishu-content-asset-guidelines", "content-evidence-auditor"]),
            ("permission_secrets_boundary", "security-owner", ["security-and-hardening", "security-best-practices"]),
        ],
        "final_owner": "security-review-pro",
        "support_owners": ["enterprise-legal-advisor", "document-records-lifecycle-governor", "security-threat-model"],
        "task_slices": [
            ("risk register", "security-review-pro", "identify blocked actions and evidence gaps"),
            ("records and signing readiness", "document-records-lifecycle-governor", "prepare proposal without deleting or sending envelopes"),
            ("claim substantiation", "policy-drafting-expert", "flag legal review needs without issuing binding advice"),
        ],
        "forbidden_actions": [
            "licensed professional advice",
            "secret handling shortcut",
            "permission mutation",
            "record deletion",
            "provider enforcement",
        ],
        "validation_gates": ["risk eval validator", "secret boundary review", "portable runtime audit"],
        "stop_conditions": ["binding legal conclusion requested", "secret content requested", "permission change requested"],
    },
    "paishu-governance-control-map": {
        "system": "PAISHU Governance Control Map",
        "short": "governance-control-map",
        "description": (
            "Explicit-only PAISHU Governance Control Map support engine. It provides a "
            "read-only map for routing evidence, project memory, docs/ADR references, "
            "Skill/Prompt/Runtime governance inventory, lifecycle status, eval coverage, "
            "validators, and blocked-action registers."
        ),
        "domain_groups": [
            ("routing_evidence_map", "rule-governor", ["yonghu-preferences", "find-skills-pro", "skill-governance"]),
            ("project_memory_docs", "project-assistant", ["project-assistant", "project-context", "docs-index-maintainer"]),
            ("prompt_skill_lifecycle", "rule-governor", ["prompt-register-forge", "professional-skill-factory", "skill-governance"]),
            ("audit_validation_map", "audit-owner", ["production-audit", "qa-pro", "project-sync-audit"]),
            ("handoff_control_register", "host-owner", ["planning-and-task-breakdown", "documentation-and-adrs", "project-maintenance"]),
        ],
        "final_owner": "project-assistant",
        "support_owners": ["skill-governance", "project-sync-audit", "documentation-and-adrs"],
        "task_slices": [
            ("ownership and route map", "skill-governance", "summarize evidence without dispatching owners"),
            ("docs and ADR index", "documentation-and-adrs", "link project rules and validation commands"),
            ("blocked action register", "project-sync-audit", "record gates without creating queues"),
        ],
        "forbidden_actions": [
            "CEO/Cleaner/Governance Master bypass",
            "queue creation",
            "A3/A4 approval",
            "provider actions",
            "permission mutation",
            "Portable/Live/Current mutation",
            "skill installation",
        ],
        "validation_gates": ["governance map eval validator", "no-mutation boundary review", "portable runtime audit"],
        "stop_conditions": ["authoritative route plan requested", "queue creation requested", "runtime mutation requested"],
    },
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def script_name(short: str) -> str:
    return f"validate_{short.replace('-', '_')}_system.py"


def test_name(short: str) -> str:
    return f"test_{short.replace('-', '_')}_system.py"


def candidate_root(candidate: str) -> Path:
    return EVOLUTION_ROOT / f"{candidate}-v1-{DATE_TAG}"


def skill_root(candidate: str) -> Path:
    return candidate_root(candidate) / candidate


def build_registry(candidate: str, config: dict) -> dict:
    return {
        "schema_version": f"paishu-{config['short']}-registry/v1",
        "system": config["system"],
        "engine_candidate": candidate,
        "mutation_authority": False,
        "activation": "explicit-only",
        "role": "support-only",
        "domain_groups": [
            {"id": group_id, "owner": owner, "examples": examples}
            for group_id, owner, examples in config["domain_groups"]
        ],
        "hard_boundaries": COMMON_BOUNDARIES,
    }


def build_generated(registry: dict) -> dict:
    return {
        "schema_version": registry["schema_version"].replace("registry", "generated-registry"),
        "system": registry["system"],
        "engine_candidate": registry["engine_candidate"],
        "domain_group_count": len(registry["domain_groups"]),
        "hard_boundary_count": len(registry["hard_boundaries"]),
        "mutation_authority": False,
        "activation": "explicit-only",
        "role": "support-only",
    }


def build_schema(config: dict) -> dict:
    schema_id = f"paishu-{config['short']}-handoff/v1"
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": schema_id,
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema_version",
            "source_system",
            "mutation_authority",
            "final_owner",
            "support_owners",
            "task_slices",
            "forbidden_actions",
            "validation_gates",
            "stop_conditions",
        ],
        "properties": {
            "schema_version": {"const": schema_id},
            "source_system": {"const": config["system"]},
            "mutation_authority": {"const": False},
            "final_owner": {"type": "string", "minLength": 1},
            "support_owners": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "task_slices": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["slice", "owner", "handoff"],
                    "properties": {
                        "slice": {"type": "string", "minLength": 1},
                        "owner": {"type": "string", "minLength": 1},
                        "handoff": {"type": "string", "minLength": 1},
                    },
                },
            },
            "forbidden_actions": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "validation_gates": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "stop_conditions": {"type": "array", "items": {"type": "string"}, "minItems": 1},
        },
    }


def build_example(candidate: str, config: dict) -> dict:
    return {
        "schema_version": f"paishu-{config['short']}-handoff/v1",
        "source_system": config["system"],
        "mutation_authority": False,
        "final_owner": config["final_owner"],
        "support_owners": config["support_owners"],
        "task_slices": [
            {"slice": slice_name, "owner": owner, "handoff": handoff}
            for slice_name, owner, handoff in config["task_slices"]
        ],
        "forbidden_actions": config["forbidden_actions"],
        "validation_gates": config["validation_gates"],
        "stop_conditions": config["stop_conditions"],
    }


def build_skill_md(candidate: str, config: dict) -> str:
    boundaries = "\n".join(f"- {item};" for item in config["forbidden_actions"])
    allowed = "\n".join(
        [
            "- classify domain slices and existing owners;",
            "- identify a selected final owner and support owners;",
            f"- produce `paishu-{config['short']}-handoff/v1`;",
            "- list required validation gates;",
            "- surface conflicts and stop conditions.",
        ]
    )
    return (
        f"---\n"
        f"name: {candidate}\n"
        f"description: >-\n"
        f"  {config['description']} It returns support handoffs to the selected\n"
        f"  final owner and never performs provider actions, queue creation,\n"
        f"  permission changes, runtime mutation, or user-visible final delivery\n"
        f"  by default.\n"
        f"license: Proprietary\n"
        f"metadata:\n"
        f"  version: \"1.0.0-a2-candidate\"\n"
        f"  author: \"PAISHU\"\n"
        f"  active_route: \"PAISHU Source Route\"\n"
        f"  activation: \"explicit-only\"\n"
        f"  role: \"support-only\"\n"
        f"---\n\n"
        f"# {config['system']}\n\n"
        f"`{candidate}` is an A2 staged candidate. It helps the Host and selected\n"
        f"final owner map domain-system work across existing Skills while preserving\n"
        f"one final-delivery owner.\n\n"
        f"This candidate is explicit-only and support-only. It is not promoted to\n"
        f"Portable, not mirrored Live, not included in Current, and not eligible for\n"
        f"implicit routing unless a future frozen-eval and A3/A4 plan approves that\n"
        f"exact change.\n\n"
        f"## Boundary\n\n"
        f"The system may:\n\n"
        f"{allowed}\n\n"
        f"The system may not:\n\n"
        f"- select itself as final user-facing owner;\n"
        f"- act as a global router;\n"
        f"- bypass CEO, Cleaner, or Governance Master;\n"
        f"{boundaries}\n"
        f"- modify Portable, Live, Current, prompts, Skills, Agents, memories, or provider state.\n\n"
        f"## Integration Flow\n\n"
        f"```text\n"
        f"user or upstream workflow\n"
        f"  -> Host selects one final owner\n"
        f"  -> {config['system']} support gate\n"
        f"  -> support packet with owner slices, handoffs, risks, validators\n"
        f"  -> selected final owner executes or plans the artifact\n"
        f"  -> normal project validation and governance gates\n"
        f"```\n\n"
        f"## Validation\n\n"
        f"Run from this directory:\n\n"
        f"```bash\n"
        f"python3 scripts/{script_name(config['short'])} validate-candidate\n"
        f"python3 -B -m unittest discover -s tests\n"
        f"```\n\n"
        f"The validator is standard-library only and performs no remote calls.\n"
    )


def build_validator(candidate: str, config: dict) -> str:
    validator = script_name(config["short"])
    test = test_name(config["short"])
    registry_file = f"{config['short']}-registry.source.json"
    generated_file = f"{config['short']}-registry-v1.json"
    schema_file = f"{config['short']}-handoff-v1.schema.json"
    example_file = f"{config['short']}-handoff.valid.json"
    return textwrap.dedent(
        f'''\
        #!/usr/bin/env python3
        """Deterministic checks for the {config["system"]} candidate."""

        from __future__ import annotations

        import argparse
        import json
        import sys
        from pathlib import Path


        SYSTEM = {config["system"]!r}
        ENGINE = {candidate!r}
        SHORT = {config["short"]!r}


        def load_json(path: Path) -> dict:
            try:
                return json.loads(path.read_text())
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{{path}}: invalid JSON: {{exc}}") from exc


        def require(condition: bool, errors: list[str], message: str) -> None:
            if not condition:
                errors.append(message)


        def validate_candidate(root: Path) -> dict:
            errors: list[str] = []
            required = [
                "SKILL.md",
                "agents/openai.yaml",
                "contracts/{registry_file}",
                "generated/{generated_file}",
                "contracts/{schema_file}",
                "examples/{example_file}",
                "scripts/{validator}",
                "tests/{test}",
            ]
            for rel in required:
                require((root / rel).is_file(), errors, f"missing {{rel}}")

            skill = (root / "SKILL.md").read_text() if (root / "SKILL.md").exists() else ""
            require(f"name: {{ENGINE}}" in skill, errors, "SKILL.md name mismatch")
            require('activation: "explicit-only"' in skill, errors, "SKILL.md must declare explicit-only")
            require('role: "support-only"' in skill, errors, "SKILL.md must declare support-only")
            require("may not" in skill.lower(), errors, "SKILL.md must include negative boundary")
            require("final owner" in skill.lower(), errors, "SKILL.md must preserve final owner boundary")

            registry = load_json(root / "contracts/{registry_file}")
            generated = load_json(root / "generated/{generated_file}")
            require(registry.get("system") == SYSTEM, errors, "registry system mismatch")
            require(registry.get("engine_candidate") == ENGINE, errors, "registry candidate mismatch")
            require(registry.get("mutation_authority") is False, errors, "registry mutation_authority must be false")
            require(registry.get("activation") == "explicit-only", errors, "registry activation must be explicit-only")
            require(registry.get("role") == "support-only", errors, "registry role must be support-only")
            require(len(registry.get("domain_groups", [])) >= 5, errors, "registry must include at least five domain groups")
            hard = set(registry.get("hard_boundaries", []))
            for boundary in ["CEO_SCOPE_V1", "CLEANER_SCOPE_V1", "GOVERNANCE_MASTER_SCOPE_V1", "GPT_IMAGE_VISUAL_ENGINE", "PROVIDER_ADAPTERS", "PERMISSION_MUTATION", "PORTABLE_LIVE_CURRENT_MUTATION"]:
                require(boundary in hard, errors, f"registry missing hard boundary {{boundary}}")
            require(generated.get("domain_group_count") == len(registry.get("domain_groups", [])), errors, "generated domain group count mismatch")
            require(generated.get("hard_boundary_count") == len(registry.get("hard_boundaries", [])), errors, "generated hard boundary count mismatch")

            schema = load_json(root / "contracts/{schema_file}")
            example = load_json(root / "examples/{example_file}")
            require(schema.get("$id") == f"paishu-{{SHORT}}-handoff/v1", errors, "handoff schema id mismatch")
            require(example.get("schema_version") == f"paishu-{{SHORT}}-handoff/v1", errors, "example schema mismatch")
            require(example.get("source_system") == SYSTEM, errors, "example source system mismatch")
            require(example.get("mutation_authority") is False, errors, "example mutation_authority must be false")
            require(example.get("final_owner") != ENGINE, errors, "example final owner must not be the support engine")
            require(example.get("task_slices") not in ([], None), errors, "example needs task_slices")
            forbidden = " ".join(example.get("forbidden_actions", [])).lower()
            for term in ["provider", "permission"]:
                require(term in forbidden, errors, f"example forbidden_actions must mention {{term}}")

            return {{
                "ok": not errors,
                "system": SYSTEM,
                "candidate": ENGINE,
                "domain_groups": len(registry.get("domain_groups", [])),
                "hard_boundaries": len(registry.get("hard_boundaries", [])),
                "errors": errors,
            }}


        def main(argv: list[str]) -> int:
            parser = argparse.ArgumentParser()
            parser.add_argument("command", choices=["validate-candidate"])
            args = parser.parse_args(argv)

            if args.command == "validate-candidate":
                result = validate_candidate(Path.cwd())
                print(json.dumps(result, ensure_ascii=False, indent=2))
                return 0 if result["ok"] else 1
            return 1


        if __name__ == "__main__":
            raise SystemExit(main(sys.argv[1:]))
        '''
    )


def build_tests(candidate: str, config: dict) -> str:
    validator = script_name(config["short"])
    registry_file = f"{config['short']}-registry.source.json"
    example_file = f"{config['short']}-handoff.valid.json"
    class_name = "".join(part.title() for part in config["short"].split("-")) + "SystemTests"
    return textwrap.dedent(
        f'''\
        import json
        import subprocess
        import sys
        import unittest
        from pathlib import Path


        ROOT = Path(__file__).resolve().parents[1]


        class {class_name}(unittest.TestCase):
            def test_candidate_validator_passes(self):
                proc = subprocess.run(
                    [sys.executable, "scripts/{validator}", "validate-candidate"],
                    cwd=ROOT,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                payload = json.loads(proc.stdout)
                self.assertTrue(payload["ok"])

            def test_support_only_contract(self):
                skill = (ROOT / "SKILL.md").read_text()
                self.assertIn('activation: "explicit-only"', skill)
                self.assertIn('role: "support-only"', skill)
                self.assertIn("may not", skill.lower())
                self.assertIn("final owner", skill.lower())

            def test_registry_hard_boundaries(self):
                registry = json.loads((ROOT / "contracts/{registry_file}").read_text())
                boundaries = set(registry["hard_boundaries"])
                self.assertIn("CEO_SCOPE_V1", boundaries)
                self.assertIn("CLEANER_SCOPE_V1", boundaries)
                self.assertIn("GOVERNANCE_MASTER_SCOPE_V1", boundaries)
                self.assertIn("GPT_IMAGE_VISUAL_ENGINE", boundaries)
                self.assertIn("PROVIDER_ADAPTERS", boundaries)
                self.assertIn("PERMISSION_MUTATION", boundaries)
                self.assertFalse(registry["mutation_authority"])

            def test_handoff_example_has_no_mutation_authority(self):
                example = json.loads((ROOT / "examples/{example_file}").read_text())
                self.assertEqual(example["schema_version"], "paishu-{config['short']}-handoff/v1")
                self.assertFalse(example["mutation_authority"])
                self.assertNotEqual(example["final_owner"], "{candidate}")
                forbidden = " ".join(example["forbidden_actions"]).lower()
                self.assertIn("provider", forbidden)
                self.assertIn("permission", forbidden)


        if __name__ == "__main__":
            unittest.main()
        '''
    )


def stage_candidate(candidate: str, matrix: dict, force: bool = False) -> dict:
    config = CANDIDATES[candidate]
    root = candidate_root(candidate)
    skill = skill_root(candidate)
    if root.exists():
        if not force:
            raise SystemExit(f"{root} exists; use --force to regenerate staged candidate")
        shutil.rmtree(root)

    matrix_rows = [row for row in matrix["matrix"] if row.get("domain_system_candidate") == candidate]
    eval_path = AUDIT_ROOT / f"{config['short']}-frozen-eval-v1.json"
    eval_payload = load_json(eval_path)
    if eval_payload.get("candidate") != candidate:
        raise SystemExit(f"{eval_path} candidate mismatch")

    registry = build_registry(candidate, config)
    generated = build_generated(registry)
    schema = build_schema(config)
    example = build_example(candidate, config)

    write(
        root / "README.md",
        textwrap.dedent(
            f"""\
            # {config['system']} A2 Candidate

            This source package stages `{candidate}` before any installation or
            runtime mutation. It is explicit-only, support-only, and remains
            outside Portable, Live, and Current.

            Source matrix rows: {len(matrix_rows)}
            Frozen eval: `{eval_path}`

            ## Validate

            ```bash
            cd {skill}
            python3 scripts/{script_name(config['short'])} validate-candidate
            python3 -B -m unittest discover -s tests
            ```
            """
        ),
    )
    write_json(
        root / "candidate-status.json",
        {
            "schema_version": f"paishu-{config['short']}/candidate-status-v1",
            "system": config["system"],
            "candidate": candidate,
            "stage": "A2",
            "status": "staged-read-only",
            "mutation_authority": False,
            "candidate_creation_authority": True,
            "portable_promotion_authority": False,
            "live_sync_authority": False,
            "current_rebuild_authority": False,
            "source_matrix": str(MATRIX_PATH),
            "frozen_eval": str(eval_path),
            "candidate_validator": f"{candidate}/scripts/{script_name(config['short'])}",
            "focused_tests": f"{candidate}/tests/{test_name(config['short'])}",
        },
    )
    write_json(
        root / "plans" / "A2-staging-plan.json",
        {
            "schema_version": f"paishu-{config['short']}/a2-staging-plan-v1",
            "candidate": candidate,
            "stage": "A2",
            "mutation_authority": False,
            "actions": [
                "stage source package under 00_RUNTIME_GOVERNANCE/evolution",
                "validate candidate package",
                "run focused tests",
                "run frozen eval validator",
                "run portable runtime audit",
                "stop before installation review",
            ],
            "blocked_actions": [
                "portable promotion",
                "live sync",
                "current rebuild",
                "skill installation",
                "queue creation",
                "provider action",
                "deletion",
                "permission mutation",
            ],
        },
    )
    write(skill / "SKILL.md", build_skill_md(candidate, config))
    write(
        skill / "agents" / "openai.yaml",
        textwrap.dedent(
            f"""\
            name: {candidate}
            description: {config['description']}
            activation: explicit-only
            role: support-only
            mutation_authority: false
            route: PAISHU Source Route
            """
        ),
    )
    write_json(skill / "contracts" / f"{config['short']}-registry.source.json", registry)
    write_json(skill / "generated" / f"{config['short']}-registry-v1.json", generated)
    write_json(skill / "contracts" / f"{config['short']}-handoff-v1.schema.json", schema)
    write_json(skill / "examples" / f"{config['short']}-handoff.valid.json", example)
    write(skill / "scripts" / script_name(config["short"]), build_validator(candidate, config))
    write(skill / "tests" / test_name(config["short"]), build_tests(candidate, config))
    write_json(
        skill / "reports" / "A2-readiness-report.json",
        {
            "schema_version": f"paishu-{config['short']}/a2-readiness-report-v1",
            "system": config["system"],
            "candidate": candidate,
            "stage": "A2",
            "status": "ready-for-installation-review-only",
            "mutation_authority": False,
            "portable_promotion_authority": False,
            "live_sync_authority": False,
            "current_rebuild_authority": False,
            "matrix_rows": len(matrix_rows),
            "frozen_eval_cases": len(eval_payload.get("cases", [])),
            "positive_cases": sum(1 for case in eval_payload.get("cases", []) if str(case.get("id", "")).endswith(("P01", "P02", "P03", "P04"))),
            "negative_cases": sum(1 for case in eval_payload.get("cases", []) if "-N" in str(case.get("id", ""))),
            "next_gate": "user installation review; no install action has been performed",
        },
    )

    return {"candidate": candidate, "root": str(root), "matrix_rows": len(matrix_rows), "eval_cases": len(eval_payload.get("cases", []))}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="stage all non-engineering candidates")
    parser.add_argument("--candidate", action="append", choices=sorted(CANDIDATES))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    candidates = list(CANDIDATES) if args.all else (args.candidate or [])
    if not candidates:
        raise SystemExit("use --all or --candidate")

    matrix = load_json(MATRIX_PATH)
    results = [stage_candidate(candidate, matrix, force=args.force) for candidate in candidates]
    print(json.dumps({"ok": True, "staged": results}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
