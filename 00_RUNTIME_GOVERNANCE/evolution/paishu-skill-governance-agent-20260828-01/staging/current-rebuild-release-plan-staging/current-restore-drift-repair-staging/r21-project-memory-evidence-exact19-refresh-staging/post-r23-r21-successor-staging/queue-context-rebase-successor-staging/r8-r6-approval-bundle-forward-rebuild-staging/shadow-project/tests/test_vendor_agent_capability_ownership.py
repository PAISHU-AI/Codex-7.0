from __future__ import annotations

import json
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
PORTABLE_CODEX = PROJECT / "portable-runtime" / ".codex" / "skills"
PORTABLE_AGENT = PROJECT / "portable-runtime" / ".agents" / "skills"
POLICY = PROJECT / "00_RUNTIME_GOVERNANCE" / "manifests" / "agent-skills-policy.json"
ROUTER = PORTABLE_CODEX / "yonghu-preferences" / "user-skills" / "skill-router-style.md"
PROVIDER_STYLE = PORTABLE_CODEX / "yonghu-preferences" / "user-skills" / "provider-adapter-style.md"


EXPECTED_OWNERS = {
    "agently-mail": "enterprise-collaboration-workbench",
    "dingtalk-workspace": "enterprise-collaboration-workbench",
    "youdaonote-operator": "enterprise-collaboration-workbench",
    "workctl": "commerce-operations-workbench",
    "volcengine-agentkit": "agent-product-delivery-lead",
    "coze-operator": "agent-product-delivery-lead",
    "huawei-agentarts-operator": "agent-product-delivery-lead",
    "aenvironment-operator": "agent-product-delivery-lead",
    "tencent-cloudbase-operator": "cloud-foundation-workbench",
    "alibabacloud-platform-operator": "cloud-foundation-workbench",
    "mimo-v2-5-tts": "role:multimedia-expert",
}


class VendorAgentCapabilityOwnershipTests(unittest.TestCase):
    def test_paishu_owner_skills_exist(self) -> None:
        for name in ("enterprise-collaboration-workbench", "commerce-operations-workbench"):
            skill = PORTABLE_CODEX / name / "SKILL.md"
            self.assertTrue(skill.exists(), name)
            text = skill.read_text(encoding="utf-8")
            self.assertIn(f"name: {name}", text)
            self.assertIn("description: Use when", text)

    def test_policy_declares_paishu_owner_and_provider_selected_activation(self) -> None:
        policy = json.loads(POLICY.read_text(encoding="utf-8"))
        rows = {row["name"]: row for row in policy["skills"]}
        self.assertEqual(set(rows), set(EXPECTED_OWNERS))
        for name, owner in EXPECTED_OWNERS.items():
            self.assertEqual(rows[name].get("paishu_owner"), owner, name)
            self.assertEqual(rows[name].get("activation"), "explicit-or-paishu-selected", name)
            self.assertTrue(rows[name].get("capability_domain"), name)
            self.assertEqual(rows[name].get("setup_policy"), "report-only-unless-authorized", name)

    def test_every_vendor_adapter_is_explicit_at_runtime(self) -> None:
        for name in EXPECTED_OWNERS:
            openai_yaml = PORTABLE_AGENT / name / "agents" / "openai.yaml"
            self.assertTrue(openai_yaml.exists(), name)
            text = openai_yaml.read_text(encoding="utf-8")
            self.assertIn("allow_implicit_invocation: false", text, name)
            self.assertIn(f"${name}", text, name)

    def test_no_duplicate_or_nested_workctl_skill_entry(self) -> None:
        self.assertFalse((PORTABLE_CODEX / "workctl").exists())
        self.assertFalse((PORTABLE_AGENT / "workctl" / "workctl-operator" / "SKILL.md").exists())
        self.assertTrue((PORTABLE_AGENT / "workctl" / "references" / "schema-and-dynamic-commands.md").exists())

    def test_generic_intent_no_longer_defaults_to_vendor_setup(self) -> None:
        agently = (PORTABLE_AGENT / "agently-mail" / "SKILL.md").read_text(encoding="utf-8")
        workctl = (PORTABLE_AGENT / "workctl" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("任何邮件相关操作时使用", agently)
        self.assertNotIn("npm install -g", agently)
        self.assertNotIn("npm install -g", workctl)
        self.assertNotIn("workctl auth login", workctl)
        self.assertIn("PAISHU", agently)
        self.assertIn("PAISHU", workctl)

    def test_workctl_recovery_does_not_recommend_retired_internal_installer(self) -> None:
        recovery = (
            PORTABLE_AGENT
            / "workctl"
            / "references"
            / "recovery-and-troubleshooting.md"
        ).read_text(encoding="utf-8")
        self.assertNotIn("@ali/work-agent-cli", recovery)
        self.assertNotIn("registry.anpm.alibaba-inc.com", recovery)
        self.assertIn("install-and-bootstrap.md", recovery)
        self.assertIn("auth-and-env.md", recovery)
        self.assertIn("不得自动安装", recovery)
        self.assertIn("不得自动登录", recovery)

    def test_router_and_provider_contract_are_platform_neutral(self) -> None:
        router = ROUTER.read_text(encoding="utf-8")
        self.assertIn("enterprise-collaboration-workbench", router)
        self.assertIn("commerce-operations-workbench", router)
        provider_style = PROVIDER_STYLE.read_text(encoding="utf-8")
        for field in (
            "capability",
            "provider",
            "availability",
            "authorization",
            "data_leaves_device",
            "cost",
            "operation",
            "result",
            "verification",
            "cleanup",
        ):
            self.assertIn(field, provider_style)


if __name__ == "__main__":
    unittest.main()
