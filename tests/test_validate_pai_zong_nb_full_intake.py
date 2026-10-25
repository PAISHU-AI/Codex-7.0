from __future__ import annotations

import importlib.util
import json
import unittest
from collections import Counter
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = PROJECT / "scripts/validate_pai_zong_nb_full_intake.py"
LEDGER_PATH = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_INTAKE_LEDGER.json"


def load_validator():
    spec = importlib.util.spec_from_file_location("full_intake_validator_test", VALIDATOR_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load validator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FullIntakeLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validator = load_validator()
        cls.result = cls.validator.validate(run_unit_tests=False)
        cls.ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
        cls.rows = cls.ledger["entries"]
        cls.by_name = {row["frontmatter_name"]: row for row in cls.rows}

    def test_validator_passes_without_recursive_test_run(self) -> None:
        self.assertTrue(self.result["ok"], self.result["errors"])

    def test_source_rows_are_exact_once(self) -> None:
        self.assertEqual(364, len(self.rows))
        self.assertEqual(364, len({row["source_relative_path"] for row in self.rows}))
        self.assertEqual(364, len(self.by_name))

    def test_aggregates_are_derived_from_rows(self) -> None:
        observed = dict(sorted(Counter(row["classification"] for row in self.rows).items()))
        self.assertEqual(self.validator.EXPECTED_COUNTS, observed)
        self.assertEqual(observed, self.ledger["classification_counts"])
        self.assertTrue(self.ledger["current_effective_accounting"]["counts_derived_from_entries"])
        self.assertFalse(self.ledger["current_effective_accounting"]["supplemental_override_used"])

    def test_current_tree_relations_match_portable(self) -> None:
        observed = Counter(row["relation"] for row in self.rows)
        self.assertEqual(77, observed["identical-overlap"])
        self.assertEqual(88, observed["divergent-overlap"])
        self.assertEqual(199, observed["source-only"])

    def test_no_retired_generic_reason_or_license_blocker_remains(self) -> None:
        for row in self.rows:
            self.assertNotIn(row["reason_code"], self.validator.BANNED_REASON_CODES)
            self.assertFalse(row["ownership_or_license_is_decision_blocker"])
            self.assertIn(row["frontmatter_name"], row["disposition_reason"])

    def test_technical_rows_are_written_into_main_ledger(self) -> None:
        technical = json.loads(self.validator.MATRIX.read_text(encoding="utf-8"))
        rows = [row for row in technical["rows"] if row["batch"] == "technical-30"]
        observed = Counter()
        for decision in rows:
            current = self.by_name[decision["source_name"]]
            observed[current["classification"]] += 1
        self.assertEqual(
            Counter({"absorb-into-existing-owner": 25, "installed-owner-authorized": 3, "reject": 2}),
            observed,
        )

    def test_rich_sources_extend_existing_gpt_image_owners(self) -> None:
        for name, (owner, reference) in self.validator.RICH_TARGETS.items():
            row = self.by_name[name]
            self.assertEqual("absorb-into-existing-owner", row["classification"])
            self.assertEqual(owner, row["nearest_owner_comparison"]["selected_owner"])
            self.assertTrue((self.validator.PORTABLE / owner / reference).is_file())

    def test_cross_domain_sentinels_use_explicit_boundaries(self) -> None:
        for name, owner in self.validator.SENTINEL_COMPARISON_OWNERS.items():
            comparison = self.by_name[name]["nearest_owner_comparison"]
            self.assertEqual(owner, comparison["selected_owner"], name)
            self.assertEqual("explicit-domain-boundary-override", comparison["selection_basis"], name)

    def test_genuine_absorptions_are_not_boilerplate_noops(self) -> None:
        absorptions = [row for row in self.rows if row["classification"] == "absorb-into-existing-owner"]
        noops = [row for row in self.rows if row["classification"] == "already-installed/no-op"]
        self.assertEqual(49, len(absorptions))
        self.assertTrue(all(row["runtime_mutation_performed"] is True for row in absorptions))
        self.assertEqual(131, len(noops))
        self.assertTrue(all(row["runtime_mutation_performed"] is False for row in noops))


if __name__ == "__main__":
    unittest.main()
