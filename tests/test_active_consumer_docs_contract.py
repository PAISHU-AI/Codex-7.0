from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DUAL_AUTHORITY_CLAIM = r"canonical portable and live\s+(?:(?:are|remain|act as|serve as)\s+)?(?:both\s+)?(?:canonical\s+)?(?:source authorities|authorities|source authority owners|authority owners|canonical sources)"

ACTIVE_CONSUMERS = (
    "README.md",
    "START_HERE.md",
    "AGENTS.md",
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md",
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md",
    "00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md",
    "docs/CURRENT_OPERATING_STATE.md",
    "docs/INDEX.md",
    "docs/project-structure.md",
    "docs/governance/paishu-cleaner-agent.md",
    "docs/governance/governance-master-routing.md",
    "docs/governance/paishu-ceo-agent.md",
    "docs/roadmap.md",
    "docs/architecture/README.md",
    "docs/decisions/portable-runtime-canonical-authority.md",
    "docs/knowledge/graph-index.md",
    "docs/knowledge/content-production-knowledge-gate.md",
    "docs/operations/post-delivery-automation.md",
    "docs/migration/portable-runtime-migration.md",
)


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


class ActiveConsumerDocsContractTests(unittest.TestCase):
    def test_operating_state_names_portable_authority_and_live_mirror_separately(self) -> None:
        text = read("docs/CURRENT_OPERATING_STATE.md")
        self.assertIn("totals are discovered", text)
        self.assertIn("Canonical Portable", text)
        self.assertIn("Live", text)

    def test_every_active_consumer_exists(self) -> None:
        for relative in ACTIVE_CONSUMERS:
            with self.subTest(relative=relative):
                self.assertTrue((ROOT / relative).is_file())

    def test_retired_route_priority_schema_and_fixed_totals_are_absent(self) -> None:
        combined = "\n".join(read(relative) for relative in ACTIVE_CONSUMERS)
        lowered = combined.lower()
        for retired in (
            "two allowed routes",
            "development route",
            "office / creative route",
            "p0-p3",
            "p0–p3",
            "p0/p3",
            "paishu-cleaner/scan-report-v1",
            "catalog `1.3.0`",
            "103-task",
            "four internal capability",
            "runtime authority owners",
            "fixed-safe/high-confidence",
            "固定安全高置信候选",
            "103 tasks",
            "current portable/live authority",
            "portable and live now",
            "both canonical portable and live",
            "live and portable mirrors",
            "live/portable mirror",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, lowered)
        # Both roots may be compared in factual inventories; they may not be
        # presented together as canonical source authorities.
        self.assertNotRegex(lowered, DUAL_AUTHORITY_CLAIM)
        self.assertIsNone(re.search(r"\b68\b", combined))

    def test_current_v7_entrypoints_and_commercial_policy_are_aligned(self) -> None:
        for relative in ("README.md", "START_HERE.md", "docs/knowledge/content-production-knowledge-gate.md"):
            text = read(relative)
            with self.subTest(relative=relative):
                self.assertIn("V7.0", text)
                self.assertNotIn("V5.5", text)
        index = read("docs/INDEX.md")
        self.assertIn("`START_HERE.md`", index)
        self.assertIn("`docs/V7.0_BILINGUAL_USER_MANUAL.md`", index)
        self.assertIn("`docs/knowledge/content-production-knowledge-gate.md`", index)
        self.assertNotIn("`docs/V6.0_BILINGUAL_USER_MANUAL.md`", index)
        self.assertNotIn("`docs/V5.5_BILINGUAL_USER_MANUAL.md`", index)

        import json
        policy = json.loads(read("docs/release/commercial-pack-marker-policy.json"))
        prompt_allow = {
            row["file"] for row in policy["warning_allow"]
            if row.get("rule") == "fixed-ending-residue" and row.get("file", "").startswith("skill_system/codex/codex-prompt-")
        }
        self.assertEqual(
            prompt_allow,
            {
                "skill_system/codex/codex-prompt-v7.0-full.md",
                "skill_system/codex/codex-prompt-v7.0-runtime.md",
            },
        )

    def test_closeout_is_report_only_and_cleaner_owned(self) -> None:
        closeout = read("scripts/post_delivery_closeout.sh")
        reporter = read("scripts/clean_after_delivery.py")
        self.assertNotIn("--apply-clean)", closeout)
        self.assertNotIn('CLEAN_CMD+=("--apply")', closeout)
        self.assertNotIn('add_argument("--apply"', reporter)
        self.assertNotIn("shutil.rmtree", reporter)
        self.assertNotIn("target.unlink", reporter)
        self.assertIn("cleanup_owner=paishu-cleaner-agent", reporter)
        release = read("scripts/final_release_check.sh")
        self.assertIn("--validate-package-excluded-ds-store", release)
        self.assertIn("package-excluded .DS_Store residue gate blocked release", release)
        for relative in (
            "README.md",
            "START_HERE.md",
            "AGENTS.md",
            "docs/operations/post-delivery-automation.md",
            "docs/migration/portable-runtime-migration.md",
        ):
            with self.subTest(relative=relative):
                self.assertIn("read-only", read(relative).lower())
                self.assertIn("paishu-cleaner-agent", read(relative))

    def test_single_route_and_runtime_authority_are_explicit(self) -> None:
        role_mesh = read("portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md")
        routing_core = read("portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md")
        routing_core_flat = re.sub(r"\s+", " ", routing_core)
        self.assertIn("only `PAISHU Source Route`", role_mesh)
        self.assertIn("lookup-only compatibility groups", role_mesh)
        self.assertIn("Canonical Portable is the highest and only runtime source authority", routing_core_flat)
        self.assertIn("Live and Current are derived", routing_core_flat)
        self.assertIn("User-facing actions use A1/A2", routing_core_flat)
        self.assertIn("platform permission remains independent", routing_core_flat)

        for relative in (
            "00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md",
            "docs/CURRENT_OPERATING_STATE.md",
            "docs/governance/paishu-cleaner-agent.md",
            "docs/roadmap.md",
        ):
            text = read(relative).lower()
            with self.subTest(relative=relative):
                self.assertIn("sole source authority", text)
                self.assertIn("live", text)
                self.assertIn("execution mirror", text)
                self.assertIn("current", text)
                self.assertIn("derivative", text)

    def test_cleaner_priority_v2_and_catalog_v14_are_current(self) -> None:
        cleaner = read("docs/governance/paishu-cleaner-agent.md")
        self.assertIn("paishu-cleaner/scan-report-v2", cleaner)
        self.assertIn("P0-P4 are cleanup priority classes only", cleaner)
        self.assertIn("P4", cleaner)
        self.assertIn("outside P0-P4", cleaner)

        for relative in (
            "docs/INDEX.md",
            "docs/project-structure.md",
            "docs/governance/paishu-ceo-agent.md",
        ):
            text = read(relative)
            with self.subTest(relative=relative):
                self.assertIn("1.4.0", text)
                self.assertIn("104", text)

        current_runtime = read("00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md")
        operating_state = read("docs/CURRENT_OPERATING_STATE.md")
        self.assertIn("totals are discovered", current_runtime)
        self.assertIn("totals are discovered", operating_state)

    def test_manifest_has_no_active_v1_or_four_level_cleaner_marker(self) -> None:
        manifest = read("portable-runtime/MANIFEST.md")
        self.assertNotIn("paishu-cleaner/scan-report-v1", manifest)
        self.assertNotIn("P0-P3", manifest)
        self.assertNotIn("P0–P3", manifest)
        self.assertIn("P0-P4", manifest)

    def test_portable_authority_memory_direction_is_one_way(self) -> None:
        migration = read("docs/migration/portable-runtime-migration.md")
        manifest = read("portable-runtime/MANIFEST.md")
        adr = read("docs/decisions/portable-runtime-canonical-authority.md")
        combined = "\n".join((migration, manifest, adr))
        migration_flat = re.sub(r"\s+", " ", migration)
        for boundary in (
            "Host memories are observe-only",
            "restore never creates, copies, renames or overwrites `$HOME/.codex/memories`",
            "including when that directory is absent",
            "`memory_restored=false`",
            "`host_memory_unchanged=true`",
            "`restore_scope=code-skills-agents-runtime-prompt`",
            "A changed observation fails verification",
            "Keep `CURRENT_PACKAGE_RUNTIME.md` inside the package",
            "never redirect it into Host memory or rename it into `extensions/ad_hoc/notes`",
            "not a precondition that triggers memory copying",
        ):
            with self.subTest(boundary=boundary):
                self.assertIn(boundary, migration_flat)
        for retired_write in (
            "review-live-only",
            "mirror-portable-to-live",
            "memory_restored=true",
            "host_memory_unchanged=false",
        ):
            with self.subTest(retired_write=retired_write):
                self.assertNotIn(retired_write, migration)
        # Reject executable Host-memory writes even if the observe-only prose remains.
        for command in re.findall(r"```(?:bash|sh)\n(.*?)```", migration, re.DOTALL):
            self.assertNotRegex(
                command,
                r"(?m)^.*\b(?:cp|rsync|mv|mkdir|install|tee)\b[^\n]*\.codex/memories",
            )
        self.assertIn("Do not refresh Canonical Portable by copying Live back into it", migration_flat)
        self.assertNotIn("Live wins", combined)
        self.assertNotIn("Live/Portable union", combined)
        self.assertNotIn('rsync -a --delete "$HOME/.codex', migration)
        self.assertIn("Live-only", combined)
        self.assertIn("Portable-owned", combined)




class AuthorityClaimSemanticsTests(unittest.TestCase):
    def test_parallel_root_facts_are_allowed(self):
        for text in ("Canonical Portable and Live each validate 18 Agent definitions", "folders are absent from Canonical Portable and Live"):
            self.assertNotRegex(text.lower(), DUAL_AUTHORITY_CLAIM)

    def test_dual_canonical_authority_claims_are_rejected(self):
        for text in ("Canonical Portable and Live are both source authorities", "Canonical Portable and Live authority owners", "Canonical Portable and Live remain canonical sources"):
            self.assertRegex(text.lower(), DUAL_AUTHORITY_CLAIM)

if __name__ == "__main__":
    unittest.main()
