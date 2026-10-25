"""Focused synthetic source/policy and real builder early-boundary checks."""
import copy
import datetime as dt
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
PROJECT = HERE.parents[3] if HERE.name == "public-guard-candidate" else HERE
sys.path[:0] = [str(HERE / "scripts"), str(PROJECT / "scripts")]
import public_distribution_preflight as gate
import rights_source_selection as source


def load_builder(name):
    spec = importlib.util.spec_from_file_location(name, HERE / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PublicGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.review = self.root / source.REVIEW
        self.review.parent.mkdir(parents=True)
        self.records = []
        self.entries = []
        for name in ("allowed", "excluded"):
            relative = gate.ROOTS[0] + "/" + name
            folder = self.root / relative
            (folder / "references").mkdir(parents=True)
            (folder / "SKILL.md").write_text("---\nname: " + name + "\n---\nSkill body\n")
            (folder / "references/component.py").write_text("VALUE = 7\n")
            (folder / "LICENSE").write_text("Synthetic reviewed permission document; fixture only\n")
            (folder / "NOTICE").write_text("Synthetic copyright and source mapping; fixture only\n")
            record = {key: "" for key in gate.RECORD_FIELDS}
            record.update(name=name, kind="portable-canonical-skill", path=relative,
                          active_route="PAISHU Source Route", origin="portable-runtime-canonical",
                          local_use_ok=True, redistribution_status="reviewed-license-and-attribution",
                          license="Synthetic", license_evidence=relative + "/LICENSE",
                          attribution_evidence=relative + "/NOTICE")
            self.records.append(record)
            rows = source.inventory(folder)
            components = [{"path": row["path"], "sha256": row["sha256"],
                           "source": {"path": relative + "/" + row["path"], "sha256": row["sha256"]},
                           "license": {"path": record["license_evidence"], "sha256": source.sha((folder / "LICENSE").read_bytes())},
                           "notice": {"path": record["attribution_evidence"], "sha256": source.sha((folder / "NOTICE").read_bytes())}}
                          for row in rows]
            self.entries.append({"path": relative, "record_sha256": source.sha(source.packed(record)),
                                 "inventory": rows, "components": components,
                                 "eligibility": "reviewed-distribution-eligible"})
        self.write_review()
        self.policy = {"schema": "paishu/public-distribution-selection-v1", "project_root": str(self.root),
                       "scope": "colleague", "issued_at": "2020-01-01T00:00:00+00:00",
                       "expires_at": "2099-01-01T00:00:00+00:00", "mutation_authority": False,
                       "source_review_sha256": source.sha(self.review.read_bytes()), "selected": self.entries}
        self.policy_path = self.root / "policy.json"

    def write_review(self):
        self.review.write_bytes(source.packed({"generated_at": "2026-10-02T00:00:00", "policy": "fixture",
                                              "active_route": "PAISHU Source Route", "record_count": len(self.records),
                                              "records": self.records}))

    def selection(self, scope="colleague"):
        self.policy_path.write_bytes(source.packed(self.policy))
        return gate.Selection(self.root, self.policy_path, source.sha(self.policy_path.read_bytes()), scope)

    def test_empty_and_missing_policy(self):
        with patch.dict(os.environ, {}, clear=True), self.assertRaisesRegex(ValueError, "public_policy_required"):
            gate.public_preflight(self.root)
        self.policy["selected"] = []
        with self.assertRaisesRegex(ValueError, "public_empty_selection"):
            self.selection()

    def test_all_licensed_bound_components(self):
        self.assertEqual(len(self.selection().recheck().selected), 2)

    def test_unproven_and_attribution_only_rejected(self):
        for status in ("manual-review-required", "license-recorded-review-before-sharing", "internal-only", "not-distribute"):
            with self.subTest(status=status):
                self.records[0]["redistribution_status"] = status
                self.write_review()
                self.policy["source_review_sha256"] = source.sha(self.review.read_bytes())
                self.entries[0]["record_sha256"] = source.sha(source.packed(self.records[0]))
                with self.assertRaisesRegex(ValueError, "public_unproven_rights"):
                    self.selection()

    def test_stale_record_tree_and_evidence(self):
        original = self.review.read_bytes()
        self.review.write_bytes(original + b" ")
        with self.assertRaisesRegex(ValueError, "public_review_drift"):
            self.selection()
        self.review.write_bytes(original)
        component = self.root / self.entries[0]["path"] / "references/component.py"
        component.write_text("VALUE = 8\n")
        with self.assertRaisesRegex(ValueError, "public_tree_drift"):
            self.selection()

    def test_bad_shape_duplicate_record_component_and_missing_component(self):
        self.records.append(copy.deepcopy(self.records[0]))
        self.write_review()
        self.policy["source_review_sha256"] = source.sha(self.review.read_bytes())
        with self.assertRaisesRegex(ValueError, "public_duplicate_record"):
            self.selection()
        self.records.pop()
        self.write_review()
        self.policy["source_review_sha256"] = source.sha(self.review.read_bytes())
        components = self.entries[0]["components"]
        self.entries[0]["components"] = components[:-1]
        with self.assertRaisesRegex(ValueError, "public_component_coverage"):
            self.selection()
        self.entries[0]["components"] = components
        duplicate = copy.deepcopy(components)
        duplicate[-1] = copy.deepcopy(duplicate[0])
        self.entries[0]["components"] = duplicate
        with self.assertRaisesRegex(ValueError, "public_component_duplicate"):
            self.selection()
        self.entries[0]["components"] = components
        self.records[0]["local_use_ok"] = "true"
        self.write_review()
        self.policy["source_review_sha256"] = source.sha(self.review.read_bytes())
        with self.assertRaisesRegex(ValueError, "public_record_shape"):
            self.selection()
        self.records[0]["local_use_ok"] = True
        self.write_review()
        self.policy["source_review_sha256"] = source.sha(self.review.read_bytes())
        self.policy["unknown"] = True
        with self.assertRaisesRegex(ValueError, "rights_fields"):
            self.selection()

    def test_internal_scope_and_expiry_rejected(self):
        self.policy["scope"] = "current-internal-only"
        with self.assertRaisesRegex(ValueError, "public_scope"):
            self.selection()
        self.policy["scope"] = "colleague"
        self.policy["expires_at"] = "2021-01-01T00:00:00+00:00"
        with self.assertRaisesRegex(ValueError, "public_expiry"):
            self.selection()

    def test_public_scope_is_exact_and_recheck_prevents_stale_copy(self):
        self.policy["scope"] = "public"
        selection = self.selection("public")
        with self.assertRaisesRegex(ValueError, "public_scope"):
            self.selection("colleague")
        (self.root / self.entries[0]["path"] / "SKILL.md").write_text("changed")
        destination = self.root / "never-created"
        with self.assertRaisesRegex(ValueError, "public_tree_drift"):
            selection.copy_runtime(destination, shutil.copytree)
        self.assertFalse(destination.exists())

    def test_license_evidence_and_source_binding_are_checked(self):
        self.entries[0]["components"][0]["license"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "public_evidence_drift"):
            self.selection()
        self.entries[0]["components"][0]["license"]["sha256"] = source.sha(
            (self.root / self.entries[0]["path"] / "LICENSE").read_bytes())
        component = next(row for row in self.entries[0]["components"] if row["path"] == "SKILL.md")
        component["source"] = component["license"]
        with self.assertRaisesRegex(ValueError, "public_source_license_binding"):
            self.selection()

    def test_real_project_missing_and_valid_internal_policy_denied_zero_write(self):
        output = self.root / "real-project-output"
        builders = (load_builder("build_asset_pack"), load_builder("build_whitelabel_colleague_packs"))
        for module in builders:
            module.PROJECT = PROJECT
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "public_policy_required"):
                builders[0].build("colleague", output, "fixture", False)
            with self.assertRaisesRegex(ValueError, "public_policy_required"):
                builders[1].main()
        observation_path = PROJECT / "00_RUNTIME_GOVERNANCE/audits/four-residual-resolution-20261002/rights-evidence/PUBLIC-FAILCLOSED-OBSERVATION.json"
        observation = json.loads(observation_path.read_bytes())
        internal_path = Path(observation["policy"])
        digest = observation["policy_sha256"]
        from rights_source_selection_v3 import Selection as InternalSelection
        internal = InternalSelection(PROJECT, internal_path, digest).recheck()
        self.assertEqual(internal.policy["scope"], "current-internal-only")
        with patch.dict(os.environ, {"PAISHU_PUBLIC_SELECTION": str(internal_path),
                                     "PAISHU_PUBLIC_SELECTION_SHA256": digest}, clear=True):
            with self.assertRaises(ValueError):
                builders[0].build("colleague", output, "fixture", False)
            with self.assertRaises(ValueError):
                builders[1].main()
        self.assertFalse(output.exists())

    def test_selected_excludes_unproven_bytes_and_agent_skill_root(self):
        self.records[1]["redistribution_status"] = "manual-review-required"
        self.write_review()
        self.policy["source_review_sha256"] = source.sha(self.review.read_bytes())
        self.policy["selected"] = self.entries[:1]
        extra = self.root / gate.ROOTS[1] / "unproven"
        extra.mkdir(parents=True)
        (extra / "SKILL.md").write_text("never selected")
        selection = self.selection()
        destination = self.root / "derivative"
        selection.copy_runtime(destination, lambda a, b: shutil.copytree(a, b, dirs_exist_ok=True))
        self.assertTrue((destination / ".codex/skills/allowed/references/component.py").is_file())
        self.assertFalse((destination / ".codex/skills/excluded").exists())
        self.assertFalse((destination / ".agents/skills/unproven").exists())
        with self.assertRaisesRegex(ValueError, "public_required_skill_excluded"):
            selection.require_skills(("excluded",))

    def test_real_builder_entrypoints_fail_before_zero_output_write(self):
        asset = load_builder("build_asset_pack")
        white = load_builder("build_whitelabel_colleague_packs")
        output = self.root / "output"
        asset.PROJECT, asset.PORTABLE_RUNTIME = self.root, self.root / "portable-runtime"
        white.PROJECT = self.root
        with patch.dict(os.environ, {}, clear=True):
            for profile in ("personal", "colleague"):
                with self.assertRaisesRegex(ValueError, "public_policy_required"):
                    asset.build(profile, output, "fixture", False)
            with patch.object(sys, "argv", ["builder", "--output-root", str(output)]):
                with self.assertRaisesRegex(ValueError, "public_policy_required"):
                    white.main()
        self.assertFalse(output.exists())

    def test_bound_but_required_vector_skill_excluded_denies_before_staging(self):
        self.selection()
        output = self.root / "excluded-output"
        environment = {"PAISHU_PUBLIC_SELECTION": str(self.policy_path),
                       "PAISHU_PUBLIC_SELECTION_SHA256": source.sha(self.policy_path.read_bytes())}
        asset = load_builder("build_asset_pack")
        white = load_builder("build_whitelabel_colleague_packs")
        asset.PROJECT, asset.PORTABLE_RUNTIME = self.root, self.root / "portable-runtime"
        white.PROJECT = self.root
        with patch.dict(os.environ, environment, clear=True):
            with self.assertRaisesRegex(ValueError, "public_required_skill_excluded"):
                asset.build("colleague", output, "fixture", False)
            with patch.object(sys, "argv", ["builder", "--output-root", str(output)]):
                with self.assertRaisesRegex(ValueError, "public_required_skill_excluded"):
                    white.main()
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
