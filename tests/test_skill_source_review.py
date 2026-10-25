#!/usr/bin/env python3
"""Regression checks for skill source-review license and attribution evidence."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


import os, sys
ROOT = Path(__file__).resolve().parents[1]
def resolve_test_paths(environment):
    project = Path(environment.get("PAISHU_SOURCE_REVIEW_REAL_PROJECT", ROOT))
    script = Path(environment.get("PAISHU_SOURCE_REVIEW_SCRIPT_UNDER_TEST", project / "scripts/generate_skill_source_review.py"))
    release = Path(environment.get("PAISHU_SOURCE_REVIEW_RELEASE_UNDER_TEST", project / "scripts/final_release_check.sh"))
    return project, script, release
REAL_PROJECT, SCRIPT, RELEASE_SCRIPT = resolve_test_paths(os.environ)
sys.path.insert(0, str(REAL_PROJECT / "scripts"))
SPEC = importlib.util.spec_from_file_location("generate_skill_source_review", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class SkillSourceReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory(dir="/private/tmp")
        self.root = Path(self.tempdir.name)
        self.skills = self.root / "portable-runtime/.codex/skills"
        self.out = self.root / "00_RUNTIME_GOVERNANCE/manifests"
        self.index = self.skills / "yonghu-preferences/user-skills/installed-professional-skills-index.md"
        self.index.parent.mkdir(parents=True)
        self.index.write_text(
            "## Legacy Compatibility Group: Engineering\n\n| Folder | Skill |\n|---|---|\n| `adapted-skill` | `adapted-skill` |\n",
            encoding="utf-8",
        )
        MODULE.PROJECT = self.root
        MODULE.OUT = self.out
        MODULE.PORTABLE_SKILLS = self.skills
        MODULE.INDEX = self.index

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def _write_skill(self, with_license: bool = True) -> Path:
        skill = self.skills / "adapted-skill"
        (skill / "references").mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "---\nname: adapted-skill\ndescription: Test adapted skill.\n---\n",
            encoding="utf-8",
        )
        (skill / "references/source-attribution.md").write_text("# Source Attribution\n", encoding="utf-8")
        if with_license:
            (skill / "LICENSE").write_text("Apache License\nVersion 2.0, January 2004\n", encoding="utf-8")
        return skill

    def test_detects_adjacent_apache_license_and_attribution(self) -> None:
        self._write_skill()
        record = MODULE.build_records()[0]
        self.assertEqual(record["license"], "Apache-2.0")
        self.assertEqual(record["redistribution_status"], "reviewed-license-and-attribution")
        self.assertTrue(record["license_evidence"].endswith("/LICENSE"))
        self.assertTrue(record["attribution_evidence"].endswith("/references/source-attribution.md"))

    def test_paishu_proprietary_allows_local_use_without_granting_redistribution(self) -> None:
        skill = self._write_skill(with_license=False)
        (skill / "SKILL.md").write_text(
            "---\nname: adapted-skill\ndescription: Test adapted skill.\n"
            "license: PAISHU-Proprietary\n---\n",
            encoding="utf-8",
        )
        (skill / "LICENSE").write_text("Copyright (c) 2026 PAISHU. All rights reserved.\n", encoding="utf-8")
        record = MODULE.build_records()[0]
        self.assertEqual(record["license"], "PAISHU-Proprietary")
        self.assertTrue(record["license_evidence"].endswith("/LICENSE"))
        self.assertTrue(record["local_use_ok"])
        self.assertEqual(record["redistribution_status"], "manual-review-required")

    def test_check_rejects_attribution_without_license(self) -> None:
        self._write_skill(with_license=False)
        records = MODULE.build_records()
        self.out.mkdir(parents=True)
        (self.out / "skill-source-review.json").write_text(
            json.dumps(MODULE.manifest_payload(records)), encoding="utf-8"
        )
        result = MODULE.check_manifest(records)
        self.assertFalse(result["ok"])
        self.assertIn("attribution-without-license", result["errors"])

    def test_check_rejects_stale_skill_set(self) -> None:
        self._write_skill()
        records = MODULE.build_records()
        self.out.mkdir(parents=True)
        stale = MODULE.manifest_payload([])
        (self.out / "skill-source-review.json").write_text(json.dumps(stale), encoding="utf-8")
        result = MODULE.check_manifest(records)
        self.assertFalse(result["ok"])
        self.assertIn("skill-name-set-mismatch", result["errors"])



class InternalCurrentSourceReviewTests(unittest.TestCase):
    setUp = SkillSourceReviewTests.setUp
    tearDown = SkillSourceReviewTests.tearDown
    _write_skill = SkillSourceReviewTests._write_skill
    def _policy(self, records, scope="current-internal-only", expired=False):
        import hashlib, datetime
        import rights_source_selection as base
        self.out.mkdir(parents=True, exist_ok=True)
        (self.out / "skill-source-review.json").write_text(json.dumps(MODULE.manifest_payload(records)))
        original_project = Path(__file__).resolve().parents[1]
        if not (original_project / base.FREEZE_PATH).is_file():
            original_project = REAL_PROJECT
        frozen = self.root / base.FREEZE_PATH
        frozen.parent.mkdir(parents=True, exist_ok=True)
        frozen.write_bytes((original_project / base.FREEZE_PATH).read_bytes())
        inventory = base.selected_inventory(self.root)
        count = sum(row["path"].endswith("/SKILL.md") and row["path"].count("/") == 1 for row in inventory)
        now = datetime.datetime.now(datetime.timezone.utc)
        policy = {"schema_version":"paishu/rights-source-selection-v1", "project_root":str(self.root),
            "canonical_skill_root":str(self.skills), "scope":scope, "decision":"include_reviewed_cleanroom",
            "excluded":[], "raw_portable_count":count, "selected_skill_count":count,
            "selected_source_inventory_sha256":base.sha(base.packed(inventory)),
            "source_review_manifest_sha256":base.sha((self.out / "skill-source-review.json").read_bytes()),
            "root_decision_sha256":base.FREEZE, "issued_at":(now-datetime.timedelta(days=2)).isoformat(),
            "expires_at":(now+datetime.timedelta(days=-1 if expired else 2)).isoformat(), "mutation_authority":False}
        path = self.root / "internal-policy.json"
        path.write_bytes(base.packed(policy)+b"\n")
        return path, base.sha(path.read_bytes())

    def test_default_paths_need_no_test_environment(self):
        project, script, release = resolve_test_paths({})
        self.assertEqual(project, ROOT)
        self.assertEqual(script, ROOT / "scripts/generate_skill_source_review.py")
        self.assertEqual(release, ROOT / "scripts/final_release_check.sh")

    def test_internal_true_v3_keeps_raw_license_failure_and_no_grant(self):
        self._write_skill(with_license=False)
        records=MODULE.build_records();p,d=self._policy(records)
        result=MODULE.check_internal_current(records,p,d)
        self.assertTrue(result["ok"])
        self.assertFalse(result["raw_source_review"]["ok"])
        self.assertIn("attribution-without-license",result["raw_source_review"]["errors"])
        self.assertEqual(result["attribution_without_license"],["adapted-skill"])
        self.assertFalse(result["rights_granted"]);self.assertFalse(result["redistribution_authorized"])
        self.assertFalse(MODULE.check_manifest(records)["ok"])

    def test_internal_rejects_public_scope_policy(self):
        self._write_skill(False);records=MODULE.build_records();p,d=self._policy(records,scope="current-and-colleague")
        with self.assertRaises(ValueError):MODULE.check_internal_current(records,p,d)

    def test_internal_rejects_bad_digest(self):
        self._write_skill(False);records=MODULE.build_records();p,d=self._policy(records)
        with self.assertRaises(ValueError):MODULE.check_internal_current(records,p,"0"*64)

    def test_internal_rejects_expired_policy(self):
        self._write_skill(False);records=MODULE.build_records();p,d=self._policy(records,expired=True)
        with self.assertRaises(ValueError):MODULE.check_internal_current(records,p,d)

    def test_internal_rejects_source_byte_drift(self):
        skill=self._write_skill(False);records=MODULE.build_records();p,d=self._policy(records)
        (skill/"SKILL.md").write_text("changed")
        with self.assertRaises(ValueError):MODULE.check_internal_current(records,p,d)

    def test_internal_rejects_manifest_byte_drift(self):
        self._write_skill(False);records=MODULE.build_records();p,d=self._policy(records)
        (self.out/"skill-source-review.json").write_text("{}")
        with self.assertRaises(ValueError):MODULE.check_internal_current(records,p,d)

    def test_internal_rejects_current_record_mismatch(self):
        self._write_skill(False);records=MODULE.build_records();bad=[dict(row,attribution_evidence="wrong") for row in records];p,d=self._policy(bad)
        result=MODULE.check_internal_current(records,p,d)
        self.assertFalse(result["ok"]);self.assertIn("internal-manifest-record-mismatch:adapted-skill",result["errors"])

    def test_internal_rejects_local_use_false(self):
        self._write_skill(False);records=MODULE.build_records();records[0]["local_use_ok"]=False;p,d=self._policy(records)
        result=MODULE.check_internal_current(records,p,d)
        self.assertFalse(result["ok"]);self.assertIn("internal-local-use-unapproved:adapted-skill",result["errors"])

    def test_internal_cli_pairs_and_generation_rejected(self):
        from unittest.mock import patch
        for argv in (["review","--check","--internal-current-selection","/missing"], ["review","--internal-current-selection","/missing","--internal-current-selection-sha256","0"*64]):
            with patch.object(sys,"argv",argv),self.assertRaises(SystemExit):MODULE.parse_args()

    def test_actual_cli_internal_and_raw_domains(self):
        import shutil, subprocess, hashlib
        self._write_skill(False);records=MODULE.build_records();p,d=self._policy(records)
        script=self.root/"scripts/generate_skill_source_review.py";script.parent.mkdir();shutil.copyfile(SCRIPT,script)
        env=dict(os.environ);env["PYTHONPATH"]=str(REAL_PROJECT/"scripts")
        for key in ("PAISHU_RIGHTS_SELECTION","PAISHU_RIGHTS_SELECTION_SHA256","PAISHU_RIGHTS_SELECTION_SCOPE"):env.pop(key,None)
        manifest=self.out/"skill-source-review.json";before=hashlib.sha256(manifest.read_bytes()).hexdigest()
        raw=subprocess.run([sys.executable,"-B",str(script),"--check"],env=env,capture_output=True,check=False)
        self.assertEqual(raw.returncode,1);self.assertIn("attribution-without-license",json.loads(raw.stdout)["errors"])
        scoped=subprocess.run([sys.executable,"-B",str(script),"--check","--internal-current-selection",str(p),"--internal-current-selection-sha256",d],env=env,capture_output=True,check=False)
        self.assertEqual(scoped.returncode,0,scoped.stderr.decode());self.assertTrue(json.loads(scoped.stdout)["ok"])
        self.assertEqual(hashlib.sha256(manifest.read_bytes()).hexdigest(),before)
    def test_raw_and_internal_reject_nonobject_manifest(self):
        self._write_skill(False);records=MODULE.build_records();p,d=self._policy(records)
        (self.out/"skill-source-review.json").write_text("[]")
        self.assertFalse(MODULE.check_manifest(records)["ok"])
        with self.assertRaises(ValueError):MODULE.check_internal_current(records,p,d)

    def test_internal_rejects_bad_name_shape(self):
        import rights_source_selection as base
        self._write_skill(False);records=MODULE.build_records();p,d=self._policy(records)
        manifest=json.loads((self.out/"skill-source-review.json").read_text());manifest["records"][0]["name"]=[]
        (self.out/"skill-source-review.json").write_text(json.dumps(manifest))
        policy=json.loads(p.read_text());policy["source_review_manifest_sha256"]=base.sha((self.out/"skill-source-review.json").read_bytes());p.write_bytes(base.packed(policy)+b"\n");d=base.sha(p.read_bytes())
        result=MODULE.check_internal_current(records,p,d);self.assertFalse(result["ok"])
        self.assertIn("internal-manifest-name-shape",result["errors"])

    def _actual_shell_source_fragment(self, package, queue):
        import shutil,subprocess
        self._write_skill(False);records=MODULE.build_records();policy,digest=self._policy(records)
        script=self.root/"scripts/generate_skill_source_review.py";script.parent.mkdir();shutil.copyfile(SCRIPT,script)
        release=RELEASE_SCRIPT.read_text()
        fragment=release.split("# BEGIN INTERNAL CURRENT SOURCE REVIEW\n",1)[1].split("# END INTERNAL CURRENT SOURCE REVIEW",1)[0]
        env=dict(os.environ);env.update(PACKAGE_NAME=package,PAISHU_CURRENT_PROFILE_QUEUE=queue,PAISHU_RIGHTS_SELECTION_SCOPE="current-internal-only",PAISHU_RIGHTS_SELECTION=str(policy),PAISHU_RIGHTS_SELECTION_SHA256=digest,SOURCE_REVIEW_JSON=str(self.root/"source-result.json"),PYTHONPATH=str(REAL_PROJECT/"scripts"))
        actual=subprocess.run(["bash","-c",'set -euo pipefail; fail() { echo "$*" >&2; exit 1; }; '+fragment],cwd=self.root,env=env,capture_output=True,check=False)
        return actual,self.root/"source-result.json"

    def test_shell_internal_rejects_source_only(self):
        actual,out=self._actual_shell_source_fragment("","/fixture-unused-queue");self.assertEqual(actual.returncode,1);self.assertFalse(out.exists())

    def test_shell_internal_rejects_nonCurrent_package(self):
        actual,out=self._actual_shell_source_fragment("other-package","/fixture-unused-queue");self.assertEqual(actual.returncode,1);self.assertFalse(out.exists())

    def test_shell_internal_rejects_missing_queue(self):
        actual,out=self._actual_shell_source_fragment("PAISHU-Codex-Current","");self.assertEqual(actual.returncode,1);self.assertFalse(out.exists())

    def test_shell_internal_dispatches_real_source_validator(self):
        actual,out=self._actual_shell_source_fragment("PAISHU-Codex-Current","/fixture-unused-queue")
        self.assertEqual(actual.returncode,0,actual.stderr.decode());result=json.loads(out.read_text());self.assertTrue(result["ok"]);self.assertFalse(result["rights_granted"])
        # This tests only the source-review fragment; it does not claim a release lease or package PASS.

    def test_actual_early_release_source_only_rejected_before_validators(self):
        import subprocess
        env=dict(os.environ);env.update(PAISHU_RIGHTS_SELECTION_SCOPE="current-internal-only",PAISHU_CURRENT_PROFILE_QUEUE="/unused-fixture")
        actual=subprocess.run(["bash",str(RELEASE_SCRIPT),"--source-only"],env=env,capture_output=True,check=False)
        self.assertEqual(actual.returncode,1);self.assertEqual(actual.stdout,b"")
        self.assertEqual(actual.stderr,b"FAIL: internal source review requires Current package and Queue\n")

    def test_actual_early_release_missing_queue_rejected_before_validators(self):
        import subprocess
        env=dict(os.environ);env.update(PAISHU_RIGHTS_SELECTION_SCOPE="current-internal-only",PAISHU_CURRENT_PROFILE_QUEUE="")
        actual=subprocess.run(["bash",str(RELEASE_SCRIPT)],env=env,capture_output=True,check=False)
        self.assertEqual(actual.returncode,1);self.assertEqual(actual.stdout,b"")
        self.assertEqual(actual.stderr,b"FAIL: internal source review requires Current package and Queue\n")


if __name__ == "__main__":
    unittest.main()
