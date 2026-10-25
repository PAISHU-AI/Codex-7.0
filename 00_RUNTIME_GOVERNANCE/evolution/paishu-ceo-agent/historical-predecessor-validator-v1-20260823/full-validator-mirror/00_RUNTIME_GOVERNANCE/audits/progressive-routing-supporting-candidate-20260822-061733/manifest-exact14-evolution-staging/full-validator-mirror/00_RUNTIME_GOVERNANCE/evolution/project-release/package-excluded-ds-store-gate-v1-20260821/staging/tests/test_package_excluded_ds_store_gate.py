#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import os
import tempfile
import unittest
import zipfile
from pathlib import Path


HERE = Path(__file__).resolve()
CANDIDATE_ROOT = HERE.parents[2]
MODULE_PATH = CANDIDATE_ROOT / "staging/scripts/package_excluded_ds_store_gate.py"
SPEC = importlib.util.spec_from_file_location("package_excluded_ds_store_gate", MODULE_PATH)
assert SPEC and SPEC.loader
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)


class PackageExcludedDsStoreGateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.contract = self.root / "current_package_contract.py"
        self.contract.write_text(
            'EXCLUDED_NAMES = {".DS_Store", "__pycache__", ".git"}\n'
            'IGNORED_DELIVERY_SURFACE_FILES = {".DS_Store"}\n',
            encoding="utf-8",
        )
        self.contract_sha = hashlib.sha256(self.contract.read_bytes()).hexdigest()
        self.zip_path = self.root / "Current.zip"
        self.write_zip({"Current/README.md": "ok"})

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_zip(self, members: dict[str, str]) -> None:
        with zipfile.ZipFile(self.zip_path, "w") as bundle:
            for name, text in members.items():
                bundle.writestr(name, text)

    def ds_files(self, count: int) -> list[Path]:
        paths: list[Path] = []
        for index in range(count):
            path = self.root / f"folder-{index}" / ".DS_Store"
            path.parent.mkdir()
            path.write_bytes(f"finder-{index}".encode())
            paths.append(path)
        return paths

    def evaluate(self, paths: list[Path]) -> dict[str, object]:
        return GATE.evaluate(
            paths,
            contract_path=self.contract,
            contract_sha256=self.contract_sha,
            zip_path=self.zip_path,
        )

    def assert_blocked(self, code: str, paths: list[Path]) -> None:
        with self.assertRaisesRegex(GATE.GateBlocked, code):
            self.evaluate(paths)

    def test_five_current_ds_store_files_are_tolerated_warning(self) -> None:
        paths = self.ds_files(5)
        result = self.evaluate(paths)
        self.assertEqual(result["status"], "tolerated-warning")
        self.assertEqual(result["residue_count"], 5)
        self.assertFalse(result["cleanup_authority"])
        self.assertFalse(result["mutation_performed"])

    def test_one_pyc_blocks(self) -> None:
        path = self.root / "module.pyc"
        path.write_bytes(b"cache")
        self.assert_blocked("RESIDUE_NOT_DS_STORE", [path])

    def test_directory_blocks(self) -> None:
        path = self.root / ".DS_Store"
        path.mkdir()
        self.assert_blocked("RESIDUE_NOT_REGULAR_FILE", [path])

    def test_symlink_blocks(self) -> None:
        target = self.root / "target"
        target.write_bytes(b"finder")
        path = self.root / ".DS_Store"
        os.symlink(target, path)
        self.assert_blocked("RESIDUE_SYMLINK_BLOCK", [path])

    def test_mixed_residue_blocks(self) -> None:
        ds = self.ds_files(1)[0]
        unknown = self.root / "unknown.tmp"
        unknown.write_bytes(b"unknown")
        self.assert_blocked("RESIDUE_NOT_DS_STORE", [ds, unknown])

    def test_package_contract_drift_blocks(self) -> None:
        paths = self.ds_files(1)
        self.contract.write_text(self.contract.read_text() + "DRIFT = True\n", encoding="utf-8")
        self.assert_blocked("PACKAGE_CONTRACT_DRIFT", paths)

    def test_zip_containing_ds_store_blocks(self) -> None:
        paths = self.ds_files(1)
        self.write_zip({"Current/.DS_Store": "finder"})
        self.assert_blocked("CURRENT_ZIP_CONTAINS_DS_STORE", paths)

    def test_zero_residue_passes_without_warning(self) -> None:
        result = self.evaluate([])
        self.assertEqual(result["status"], "zero-residue")
        self.assertIsNone(result["warning_code"])
        self.assertEqual(result["residue_count"], 0)

    def test_evaluation_performs_no_mutation(self) -> None:
        paths = self.ds_files(5)
        before = {str(path): (path.lstat().st_ino, path.read_bytes()) for path in paths}
        zip_before = self.zip_path.read_bytes()
        contract_before = self.contract.read_bytes()
        result = self.evaluate(paths)
        after = {str(path): (path.lstat().st_ino, path.read_bytes()) for path in paths}
        self.assertEqual(before, after)
        self.assertEqual(zip_before, self.zip_path.read_bytes())
        self.assertEqual(contract_before, self.contract.read_bytes())
        self.assertFalse(result["mutation_authority"])
        self.assertFalse(result["mutation_performed"])


if __name__ == "__main__":
    unittest.main()
