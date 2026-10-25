#!/usr/bin/env python3
"""Regression checks for the personal and colleague asset-pack boundaries."""

from __future__ import annotations

import hashlib
import json
import sys
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit_asset_pack_profile.py"
sys.path.insert(0, str(SCRIPT.parent))
from colleague_rights import RIGHTS_NOTICE, colleague_license_text


class AssetPackProfileTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def _write(self, path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def _mkdir(self, path: Path) -> None:
        path.mkdir(parents=True, exist_ok=True)

    def _archive(self, delivery: Path, payload: Path) -> None:
        archive = delivery / f"{payload.name}.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as handle:
            for path in payload.rglob("*"):
                if path.is_file():
                    handle.write(path, path.relative_to(delivery))
        checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
        (delivery / f"{payload.name}.SHA256.txt").write_text(
            f"{checksum}  {archive.name}\n", encoding="utf-8"
        )

    def _portable_fingerprint(self, portable: Path) -> str:
        digest = hashlib.sha256()
        for path in sorted(portable.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(portable).as_posix()
            file_hash = hashlib.sha256(path.read_bytes()).hexdigest()
            digest.update(relative.encode("utf-8"))
            digest.update(b"\0")
            digest.update(file_hash.encode("ascii"))
            digest.update(b"\n")
        return digest.hexdigest()

    def _run(self, profile: str, delivery: Path) -> dict[str, object]:
        result = subprocess.run(
            ["python3", str(SCRIPT), "--profile", profile, "--delivery-dir", str(delivery)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.stderr, "")
        payload = json.loads(result.stdout)
        payload["exit_code"] = result.returncode
        return payload

    def _make_colleague_delivery(self) -> tuple[Path, Path]:
        delivery = self.root / "colleague"
        payload = delivery / "PAIHANG-Codex-Colleague-Asset-Pack-test"
        self._write(
            delivery / "README.md",
            "# PAIHANG\n\n"
            "Run `bash scripts/restore_on_new_mac.sh --dry-run`, then "
            "`bash scripts/restore_on_new_mac.sh --apply`. After restore, invoke "
            "`paishu-ceo-agent` through `CEO_SCOPE_V1` for a global audit.\n",
        )
        self._write(
            payload / "PACKAGE_PROFILE.json",
            json.dumps(
                {
                    "profile": "colleague",
                    "package_kind": "shareable-codex-install-asset-pack",
                    "privacy_policy": "depersonalized-and-commercial-sensitive-redacted",
                    "brand": "PAIHANG",
                    "fixed_ending": "PAIHANG Cool Job",
                    "build_origin": "staging-copy",
                    "portable_input_fingerprint": "a" * 64,
                    "sanitized_runtime_fingerprint": "b" * 64,
                    "skill_authority": "portable-runtime/.codex/skills",
                    "custom_agent_policy": "excluded-personal-custom-agents",
                    "custom_agent_count": 0,
                    "install_time_personal_agent_framework": {
                        "template_kit": "tools/colleague-full-framework",
                        "personalizer": "tools/personalize/create_personal_codex_capabilities.py",
                        "generated_agent_count_full": 16,
                        "source_owner_custom_agents_in_payload": False,
                    },
                    "capability_inclusions": {
                        "personal-full-capability-framework": {
                            "template_kit": "tools/colleague-full-framework",
                            "personalizer": "tools/personalize/create_personal_codex_capabilities.py",
                        },
                        "blank-personal-runtime-memory-framework": {
                            "template_kit": "tools/colleague-full-framework/runtime-memory-template",
                            "generated_root": "personal-memory",
                        },
                        "visual-layout-rule-pack": {
                            "template_kit": "tools/colleague-full-framework/rules",
                            "generated_docs": [
                                "docs/design/visual-layout-rules.md",
                                "docs/design/content-file-output-rules.md",
                            ],
                        },
                        "local-vector-knowledge-service": {
                            "runtime_skill": "portable-runtime/.codex/skills/paihang-vector-knowledge-service",
                            "install_kit": "tools/vector-knowledge-service-kit",
                        },
                    },
                    "capability_exclusions": {
                        "personal-custom-agents": "owner-specific agents are excluded",
                    },
                }
            ),
        )
        self._mkdir(payload / "portable-runtime/.codex/memories")
        self._write(
            payload / "portable-runtime/.codex/skills/yonghu-preferences/references/owner.json",
            '{"user_display_name":"PAIHANG","fixed_ending":"PAIHANG Cool Job"}\n',
        )
        self._write(
            payload / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/communication-style.md",
            "Use PAIHANG Cool Job when a fixed ending is required.\n",
        )
        self._write(
            payload / "portable-runtime/.codex/skills/paihang-vector-knowledge-service/SKILL.md",
            "---\nname: paihang-vector-knowledge-service\ndescription: Test vector service.\n---\n",
        )
        self._write(
            payload / "tools/personalize/create_personal_codex_capabilities.py",
            "#!/usr/bin/env python3\nprint('dry-run')\n",
        )
        for relative in (
            "INSTALL-macOS.sh",
            "INGEST-KNOWLEDGE.sh",
            "INSTALL-Windows.ps1",
            "INGEST-KNOWLEDGE.ps1",
            "README.md",
            "BUILD-METADATA.txt",
            "CHECKSUMS.sha256",
            "service-source/pyproject.toml",
            "service-source/scripts/install_local_service.sh",
            "skills/knowledge-base-architect/SKILL.md",
            "skills/structured-text-pipeline/SKILL.md",
            "skills/paihang-vector-knowledge-service/SKILL.md",
        ):
            self._write(payload / "tools/vector-knowledge-service-kit" / relative, "test\n")
        framework = payload / "tools/colleague-full-framework"
        agent_keys = [
            "ceo",
            "cto",
            "cfo",
            "cio",
            "coo",
            "cro",
            "cmo",
            "cdo",
            "cco",
            "cbo",
            "cno",
            "cqo",
            "cgo",
            "cleaner",
            "content-design",
            "fde",
        ]
        self._write(
            framework / "agents/template-registry.json",
            json.dumps(
                {
                    "schema": "colleague-full-capability-framework-template/v1",
                    "template_agent_count": 16,
                    "install_time_agent_name_pattern": "<prefix>-<agent-key>-agent",
                    "payload_custom_agent_files": 0,
                    "source_owner_private_assets_included": False,
                    "agents": [
                        {
                            "key": key,
                            "display_name": f"Personal {key}",
                            "authority": "target user workspace only",
                            "generated_toml": f"$HOME/.codex/agents/<prefix>-{key}-agent.toml",
                            "generated_runtime": f"$HOME/.codex/agents/<prefix>-{key}-agent/AGENT_RUNTIME.md",
                        }
                        for key in agent_keys
                    ],
                }
            )
            + "\n",
        )
        self._write(
            framework / "agents/templates/agent-definition-template.toml",
            'name = "user-prefix-example-agent"\n'
            'description = "Template target user Agent."\n'
            'developer_instructions = """Use only the target user workspace."""\n'
            'nickname_candidates = ["Personal Agent"]\n',
        )
        for relative in (
            "README.md",
            "RUN-FIRST.md",
            "agents/templates/agent-runtime-template.md",
            "runtime-memory-template/README.md",
            "runtime-memory-template/MEMORY.md",
            "runtime-memory-template/PROFILE.md",
            "runtime-memory-template/WORKING_STYLE.md",
            "runtime-memory-template/DECISIONS.md",
            "knowledge-root-template/README.md",
            "governance-template/AGENTS.template.md",
            "governance-template/agent-routing-policy.template.md",
            "governance-template/local-knowledge-base-workflow.template.md",
            "rules/README.md",
            "rules/visual-layout-rules.md",
            "rules/content-file-output-rules.md",
        ):
            self._write(framework / relative, "target user template only\n")
        for category in (
            "00_INBOX",
            "01_FAQ",
            "02_SOP",
            "03_PEOPLE",
            "04_PRODUCTS",
            "05_CASES",
            "06_RESEARCH",
            "07_POLICIES",
            "08_INTERFACES",
            "09_RAG_MATERIALS",
            "10_GOVERNANCE",
            "99_COMPILED_SKILLS",
        ):
            self._write(framework / "knowledge-root-template" / category / ".gitkeep", "")
        checksum_lines = []
        for path in sorted(framework.rglob("*")):
            if path.is_file() and path.name != "CHECKSUMS.sha256":
                checksum_lines.append(
                    f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(framework).as_posix()}\n"
                )
        self._write(framework / "CHECKSUMS.sha256", "".join(checksum_lines))
        self._archive(delivery, payload)
        return delivery, payload

    def test_accepts_sanitized_colleague_delivery_and_external_readme(self) -> None:
        delivery, _ = self._make_colleague_delivery()

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 0)
        self.assertTrue(result["ok"])
        self.assertTrue(result["checks"]["external_readme"])
        self.assertTrue(result["checks"]["archive_matches_payload"])
        self.assertTrue(result["checks"]["retired_runtime_rule_memory_absent"])
        self.assertTrue(result["checks"]["no_colleague_memory_files"])
        self.assertTrue(result["checks"]["colleague_full_framework_boundary"])

    def test_rejects_personal_custom_agent_in_colleague_payload(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        self._write(
            payload / "portable-runtime/.codex/agents/personal-ceo.toml",
            "name = 'personal-ceo'\ndescription = 'Owner only.'\n"
            "developer_instructions = 'Use owner preferences.'\n",
        )
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("personal-custom-agents-present-or-policy-missing", result["errors"])

    def test_rejects_personal_marker_in_colleague_payload(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        self._write(payload / "portable-runtime/.codex/skills/brand-leak/SKILL.md", "PAISHU personal rule\n")
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertFalse(result["ok"])
        self.assertIn("brand-leak", result["errors"])

    def test_accepts_exact_paishu_rights_notice_and_canonical_skill_license(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        self._write(payload / "RIGHTS-NOTICE.md", RIGHTS_NOTICE)
        license_text = (
            SCRIPT.parents[1] / "portable-runtime/.codex/skills/creative-content-production/LICENSE"
        ).read_text(encoding="utf-8")
        self._write(payload / "portable-runtime/.codex/skills/creative-content-production/LICENSE", license_text)
        self._write(
            payload / "portable-runtime/.codex/skills/creative-content-production/SKILL.md",
            "license: PAISHU-Proprietary\n",
        )
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 0)
        self.assertTrue(result["checks"]["brand_clean"])

    def test_rejects_modified_rights_notice_or_fake_license(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        self._write(payload / "RIGHTS-NOTICE.md", RIGHTS_NOTICE + "PAISHU private rule\n")
        self._write(
            payload / "portable-runtime/.codex/skills/creative-content-production/LICENSE",
            "PAISHU private rule\n",
        )
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("brand-leak", result["errors"])

    def test_accepts_exact_existing_author_and_copyright_lines(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        self._write(
            payload / "portable-runtime/.codex/skills/ad-copywriter/SKILL.md",
            "  author: PAISHU\n**PAISHU** | **Copyright © 2026 by PAISHU. All rights reserved.**\n",
        )
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 0)
        self.assertTrue(result["checks"]["brand_clean"])

    def test_accepts_only_bounded_retired_brand_license_derivative(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        relative = Path("portable-runtime/.codex/skills/prototype-distiller/LICENSE")
        source = (SCRIPT.parents[1] / relative).read_text(encoding="utf-8")
        derived = colleague_license_text(relative, source)
        self.assertEqual(colleague_license_text(relative, derived), derived)
        self.assertIn("Copyright © 2026 by PAISHU", derived)
        self.assertNotIn("深澜智能", derived)
        self._write(payload / relative, derived)
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 0)
        self.assertTrue(result["checks"]["brand_clean"])

    def test_rejects_lowercase_paishu_identifier_in_colleague_path(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        self._write(payload / "portable-runtime/.codex/skills/paishu-private/SKILL.md", "safe content\n")
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("brand-leak", result["errors"])
        self.assertFalse(result["checks"]["brand_clean"])

    def test_rejects_legacy_shenlan_identifier_in_colleague_payload(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        self._write(
            payload / "portable-runtime/.codex/skills/legacy-brand/SKILL.md",
            "Legacy SHENLAN colleague marker must not ship.\n",
        )
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("brand-leak", result["errors"])
        self.assertFalse(result["checks"]["brand_clean"])

    def test_rejects_missing_portable_authority_in_colleague_metadata(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        metadata = json.loads((payload / "PACKAGE_PROFILE.json").read_text(encoding="utf-8"))
        metadata.pop("skill_authority")
        self._write(payload / "PACKAGE_PROFILE.json", json.dumps(metadata))
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("portable-runtime-authority", result["errors"])

    def test_rejects_extra_colleague_memory(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        self._write(
            payload / "portable-runtime/.codex/memories/personal-project-note.md",
            "This memory must not be distributed.\n",
        )
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("unexpected-colleague-memory", result["errors"])

    def test_rejects_readme_without_install_and_audit_instructions(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        self._write(delivery / "README.md", "# PAIHANG\n\nUse `paishu-ceo-agent`.\n")
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("external-readme", result["errors"])

    def test_rejects_readme_inside_the_archive(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        self._write(payload / "README.md", "This must stay outside the archive.\n")
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("readme-inside-archive", result["errors"])

    def test_accepts_complete_personal_runtime_payload(self) -> None:
        delivery = self.root / "personal"
        payload = delivery / "PAI-Personal-Codex-Asset-Pack-test"
        self._write(
            delivery / "README.md",
            "# Personal migration\n\nRun `bash scripts/restore_on_new_mac.sh --dry-run`, then "
            "`bash scripts/restore_on_new_mac.sh --apply`. After restore, invoke "
            "`paishu-ceo-agent` through `CEO_SCOPE_V1` for a global audit.\n",
        )
        self._write(payload / "portable-runtime/.codex/memories/MEMORY.md", "personal durable memory\n")
        self._write(payload / "portable-runtime/.codex/skills/example/SKILL.md", "---\nname: example\ndescription: Test.\n---\n")
        self._write(
            payload / "portable-runtime/.codex/agents/example-ceo.toml",
            "name = 'example-ceo'\ndescription = 'Test custom agent.'\n"
            "developer_instructions = 'Run the governed CEO contract.'\n",
        )
        self._write(payload / "portable-runtime/.agents/skills/example/SKILL.md", "---\nname: example\ndescription: Test.\n---\n")
        self._write(payload / "services/paishu-vector-knowledge-service/pyproject.toml", "[project]\nname='paishu-kb'\n")
        self._write(
            payload / "PACKAGE_PROFILE.json",
            json.dumps(
                {
                    "profile": "personal",
                    "package_kind": "complete-full-owner-codex-migration-install-pack",
                    "custom_agent_authority": "portable-runtime/.codex/agents",
                    "custom_agent_policy": "complete-personal-custom-agent-runtime",
                    "custom_agent_count": 1,
                    "portable_runtime_fingerprint": self._portable_fingerprint(payload / "portable-runtime"),
                }
            ),
        )
        self._archive(delivery, payload)

        result = self._run("personal", delivery)

        self.assertEqual(result["exit_code"], 0)
        self.assertTrue(result["ok"])

    def test_rejects_personal_payload_with_mismatched_runtime_fingerprint(self) -> None:
        delivery = self.root / "personal-fingerprint"
        payload = delivery / "PAI-Personal-Codex-Asset-Pack-test"
        self._write(
            delivery / "README.md",
            "# Personal migration\n\nRun `--dry-run`, then `--apply`, and invoke "
            "`paishu-ceo-agent` through `CEO_SCOPE_V1` for a global audit.\n",
        )
        self._write(payload / "portable-runtime/.codex/memories/MEMORY.md", "personal durable memory\n")
        self._write(payload / "portable-runtime/.codex/skills/example/SKILL.md", "---\nname: example\ndescription: Test.\n---\n")
        self._write(
            payload / "portable-runtime/.codex/agents/example-ceo.toml",
            "name = 'example-ceo'\ndescription = 'Test custom agent.'\n"
            "developer_instructions = 'Run the governed CEO contract.'\n",
        )
        self._write(payload / "portable-runtime/.agents/skills/example/SKILL.md", "---\nname: example\ndescription: Test.\n---\n")
        self._write(payload / "services/paishu-vector-knowledge-service/pyproject.toml", "[project]\nname='paishu-kb'\n")
        self._write(
            payload / "PACKAGE_PROFILE.json",
            json.dumps(
                {
                    "profile": "personal",
                    "package_kind": "complete-full-owner-codex-migration-install-pack",
                    "custom_agent_authority": "portable-runtime/.codex/agents",
                    "custom_agent_policy": "complete-personal-custom-agent-runtime",
                    "custom_agent_count": 1,
                    "portable_runtime_fingerprint": "not-the-real-fingerprint",
                }
            ),
        )
        self._archive(delivery, payload)

        result = self._run("personal", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("personal-runtime-fingerprint", result["errors"])

    def test_rejects_personal_payload_with_invalid_custom_agent_schema(self) -> None:
        delivery = self.root / "personal-invalid-agent"
        payload = delivery / "PAI-Personal-Codex-Asset-Pack-test"
        self._write(
            delivery / "README.md",
            "# Personal migration\n\nRun `--dry-run`, then `--apply`, and invoke "
            "`paishu-ceo-agent` through `CEO_SCOPE_V1` for a global audit.\n",
        )
        self._write(payload / "portable-runtime/.codex/memories/MEMORY.md", "memory\n")
        self._write(payload / "portable-runtime/.codex/skills/example/SKILL.md", "---\nname: example\ndescription: Test.\n---\n")
        self._write(payload / "portable-runtime/.agents/skills/example/SKILL.md", "---\nname: example\ndescription: Test.\n---\n")
        self._write(payload / "portable-runtime/.codex/agents/broken.toml", "name = 'broken'\n")
        self._write(payload / "services/paishu-vector-knowledge-service/pyproject.toml", "[project]\nname='paishu-kb'\n")
        self._write(
            payload / "PACKAGE_PROFILE.json",
            json.dumps(
                {
                    "profile": "personal",
                    "package_kind": "complete-full-owner-codex-migration-install-pack",
                    "custom_agent_authority": "portable-runtime/.codex/agents",
                    "custom_agent_policy": "complete-personal-custom-agent-runtime",
                    "custom_agent_count": 1,
                    "portable_runtime_fingerprint": self._portable_fingerprint(payload / "portable-runtime"),
                }
            ),
        )
        self._archive(delivery, payload)

        result = self._run("personal", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("personal-custom-agent-contract", result["errors"])

    def test_rejects_colleague_package_without_shareable_install_privacy_contract(self) -> None:
        delivery, payload = self._make_colleague_delivery()
        metadata = json.loads((payload / "PACKAGE_PROFILE.json").read_text(encoding="utf-8"))
        metadata.pop("privacy_policy")
        self._write(payload / "PACKAGE_PROFILE.json", json.dumps(metadata))
        self._archive(delivery, payload)

        result = self._run("colleague", delivery)

        self.assertEqual(result["exit_code"], 1)
        self.assertIn("colleague-package-contract", result["errors"])


if __name__ == "__main__":
    unittest.main()
