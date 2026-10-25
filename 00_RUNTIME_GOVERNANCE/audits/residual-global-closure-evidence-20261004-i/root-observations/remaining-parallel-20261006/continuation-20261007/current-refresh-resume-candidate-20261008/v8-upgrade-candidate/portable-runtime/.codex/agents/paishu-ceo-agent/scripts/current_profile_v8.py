"""Additive Current profile candidate. No install, Queue mutation or memory writes.

The caller supplies a Root-reviewed envelope digest independently of settlement
input. A settlement cannot authorize its own envelope. Production integration
must freeze that trusted caller binding before using this module.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

SCHEMA = "paishu-ceo-agent/fresh-memory-settlement-v8"
ENVELOPE_SCHEMA = "paishu/root-current-source-profile-envelope-v1"
IMPLEMENTATIONS = (
    "scripts/current_package_contract.py", "scripts/rights_source_selection.py",
    "scripts/rights_source_selection_v2.py", "scripts/rights_source_selection_v3.py",
)
ENVELOPE_FIELDS = {
    "schema_version", "scope", "policy_relative_path", "policy_sha256",
    "selected_inventory_sha256", "selected_skill_count", "implementation_hashes",
    "issued_at", "expires_at", "mutation_authority", "approval_evidence_sha256",
    "public_distribution_authorized", "host_memory_write_authorized",
}
SHA = re.compile(r"^[0-9a-f]{64}$")


class ProfileError(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise ProfileError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_bound(project, relative, expected_hash, private=False):
    need(isinstance(relative, str) and relative and not Path(relative).is_absolute()
         and ".." not in Path(relative).parts, "profile path invalid")
    target = project / relative
    need(target.resolve() == target and not any(p.is_symlink() for p in (target, *target.parents)), "profile symlink/path drift")
    fd = os.open(target, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "profile file type/alias invalid")
        if private:
            need(stat.S_IMODE(before.st_mode) == 0o600, "Root envelope mode must be 0600")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            data = stream.read()
        after = os.fstat(fd)
        current = target.stat()
        need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
             == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
             and (after.st_dev, after.st_ino) == (current.st_dev, current.st_ino), "profile read race")
    finally:
        os.close(fd)
    need(isinstance(expected_hash, str) and SHA.fullmatch(expected_hash)
         and digest(data) == expected_hash, "profile file hash drift")
    return data


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate envelope key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda _: (_ for _ in ()).throw(ProfileError("nonfinite JSON")))


class CurrentProfileV8:
    def __init__(self, runtime, project, envelope_relative_path, trusted_envelope_sha256, *, readonly_inspection=False):
        # This digest must come from Root's approved exact task context; never
        # copy it from value[source_selection] or an old Queue approval.
        self.runtime = runtime
        need(type(readonly_inspection) is bool, "readonly mode invalid")
        self.readonly_inspection = readonly_inspection
        self.project = Path(project)
        need(self.project.is_absolute() and self.project.resolve() == self.project, "project path invalid")
        self.relative = envelope_relative_path
        self.sha256 = trusted_envelope_sha256
        self.envelope = strict_json(read_bound(self.project, self.relative, self.sha256, private=True))
        e = self.envelope
        need(isinstance(e, dict) and set(e) == ENVELOPE_FIELDS, "Root envelope fields invalid")
        need(e["schema_version"] == ENVELOPE_SCHEMA and e["scope"] == "current-internal-only"
             and e["mutation_authority"] is False and e["public_distribution_authorized"] is False
             and e["host_memory_write_authorized"] is False, "Root envelope authority invalid")
        need(type(e["selected_skill_count"]) is int and e["selected_skill_count"] > 0, "source count invalid")
        need(all(isinstance(e[k], str) and SHA.fullmatch(e[k]) for k in
                 ("policy_sha256", "selected_inventory_sha256", "approval_evidence_sha256")), "Root envelope digest invalid")
        start = runtime.parse_time(e["issued_at"], "envelope issued_at")
        end = runtime.parse_time(e["expires_at"], "envelope expires_at")
        self._time(start, end)
        need(isinstance(e["implementation_hashes"], dict)
             and set(e["implementation_hashes"]) == set(IMPLEMENTATIONS), "implementation binding set invalid")
        self.recheck()

    def _time(self, start, end):
        now = self.runtime.parse_time(self.runtime.now(), "now")
        need(start < end and start <= now, "Root envelope not yet valid/invalid period")
        need(self.readonly_inspection or now < end, "Root envelope expired/not yet valid")

    def _execution_authority(self):
        need(not self.readonly_inspection, "readonly profile execution refused")
        self.recheck()

    def recheck(self):
        read_bound(self.project, self.relative, self.sha256, private=True)
        start = self.runtime.parse_time(self.envelope["issued_at"], "envelope issued_at")
        end = self.runtime.parse_time(self.envelope["expires_at"], "envelope expires_at")
        self._time(start, end)
        for relative, sha256 in self.envelope["implementation_hashes"].items():
            read_bound(self.project, relative, sha256)
        read_bound(self.project, self.envelope["policy_relative_path"], self.envelope["policy_sha256"])
        return self

    def source_binding(self):
        e = self.envelope
        return {
            "path": str(self.project / e["policy_relative_path"]), "sha256": e["policy_sha256"],
            "code_sha256": e["implementation_hashes"]["scripts/rights_source_selection_v3.py"],
            "v2_code_sha256": e["implementation_hashes"]["scripts/rights_source_selection_v2.py"],
            "base_code_sha256": e["implementation_hashes"]["scripts/rights_source_selection.py"],
            "selected_inventory_sha256": e["selected_inventory_sha256"],
            "selected_skill_count": e["selected_skill_count"], "scope": e["scope"],
            "root_envelope_path": str(self.project / self.relative), "root_envelope_sha256": self.sha256,
        }

    def validate_settlement(self, value, outcome):
        r = self.runtime
        self.recheck()
        need(isinstance(value, dict) and set(value) == r.V7_FIELDS
             and value.get("schema_version") == SCHEMA, "v8 settlement shape invalid")
        need(outcome == "SUCCEEDED" and value.get("agent_runtime_mutation") is False
             and value.get("durable_memory_union_authorized") is False
             and value.get("successor_required") is False and value.get("actor_attribution") == "unknown"
             and value.get("settlement_status") == "current_profile_ready", "v8 authority/outcome invalid")
        before = r.validate_profile_snapshot(value["before"])
        after = r.validate_profile_snapshot(value["after"])
        need(before == after and value.get("observed_changes") is False, "v8 memory settlement drift")
        refs = r._str_list(value["audit_evidence_refs"], "v8 evidence", nonempty=True)
        need(len(set(refs)) >= 2, "v8 independent before/after evidence missing")
        profile = value["profile_binding"]
        need(isinstance(profile, dict) and set(profile) == {
            "contract_sha256", "source_manifest_sha256", "runtime_manifest_sha256", "note_sha256", "note_size"}, "v8 profile binding fields invalid")
        need(profile["contract_sha256"] == self.envelope["implementation_hashes"]["scripts/current_package_contract.py"], "v8 contract drift")
        need(all(isinstance(profile[k], str) and SHA.fullmatch(profile[k]) for k in
                 ("contract_sha256", "source_manifest_sha256", "runtime_manifest_sha256", "note_sha256"))
             and type(profile["note_size"]) is int and profile["note_size"] >= 0, "v8 note binding invalid")
        need(value["source_selection"] == self.source_binding(), "v8 Root source selection drift")
        pre = value["current_pre_hashes"]
        need(isinstance(pre, dict) and len(pre) == 6 and all(isinstance(k, str)
             and isinstance(v, str) and SHA.fullmatch(v) for k, v in pre.items()), "v8 exact-six prestate invalid")
        return value

    def policy(self):
        self.recheck()
        # Avoid accepting stale cached selector globals from another fixture or
        # source root after the approved implementation hashes have been checked.
        names = ("rights_source_selection", "rights_source_selection_v2", "rights_source_selection_v3")
        saved = {name: sys.modules.get(name) for name in names}
        scripts = str(self.project / "scripts")
        previous_path = list(sys.path)
        try:
            for name in names:
                sys.modules.pop(name, None)
            sys.path.insert(0, scripts)
            import rights_source_selection_v3 as selector
            p = selector.Selection(self.project, self.project / self.envelope["policy_relative_path"], self.envelope["policy_sha256"])
            need(p.selected_skill_count == self.envelope["selected_skill_count"]
                 and p.policy["selected_source_inventory_sha256"] == self.envelope["selected_inventory_sha256"], "v8 inventory/count drift")
            parity = p.source_parity()
            need(parity.get("code_source_parity") is True and parity.get("selected_code_source_parity") is True
                 and parity.get("runtime_state_content_read") is False, "v8 source parity failed")
            return p
        finally:
            sys.path[:] = previous_path
            for name in names:
                sys.modules.pop(name, None)
                if saved[name] is not None:
                    sys.modules[name] = saved[name]

    def profile_binding(self):
        """Root-bound V8 projection, with the unchanged V5 manifest checks.

        Readonly history inspection may project; execution still passes the
        existing caller authority gates. Never change legacy V5 constants.
        """
        self.recheck()
        policy = self.policy()
        previous_path = list(sys.path)
        try:
            sys.path.insert(0, str(self.project / "scripts"))
            projected = dict(self.runtime.v5_profile_binding(self.project, policy))
        finally:
            sys.path[:] = previous_path
        projected["contract_sha256"] = self.envelope["implementation_hashes"]["scripts/current_package_contract.py"]
        return projected

    def live_binding(self, queue, value):
        self._execution_authority()
        self.validate_settlement(value, "SUCCEEDED")
        need(queue["project_root"] == str(self.project), "v8 project drift")
        need(set(value["current_pre_hashes"]) == set(self.runtime._current_exact_six(queue)), "v8 exact-six targets drift")
        bridge=getattr(self.runtime,'POSTBUILD_NATIVE_BRIDGE',None)
        if bridge is not None and bridge.c.get('package_host_observation_policy') is not None:
            need(queue['queue_id']==bridge.c['queue_id'], 'v8 observation Queue scope')
            original=self.runtime.read_json(bridge.ctl.path)
            bridge.validate(original,check_metadata=False)
            need(value==original['postbuild_resume']['settlement'], 'v8 authenticated settlement scope')
            need(bridge.ctl.observe(original,value['after'])['package_guard_permitted'], 'v8 Host memory drift')
        else:
            need(value["after"] == self.runtime.current_profile_memory_snapshot(queue), "v8 Host memory drift")
        policy = self.policy()
        projected = self.profile_binding()
        need(value["profile_binding"] == projected, "v8 projection drift")
        return policy

    def prestate(self, queue, value, fresh_approved_prehashes):
        self._execution_authority()
        self.validate_settlement(value, "SUCCEEDED")
        targets = self.runtime._current_exact_six(queue)
        need(isinstance(fresh_approved_prehashes, dict) and set(fresh_approved_prehashes) == set(targets)
             and fresh_approved_prehashes == value["current_pre_hashes"], "v8 exact-six fresh approval drift")
        for target in targets:
            relative = Path(target).relative_to(self.project).as_posix()
            read_bound(self.project, relative, fresh_approved_prehashes[target])
        return dict(fresh_approved_prehashes)

    def build_arguments(self, value):
        self._execution_authority()
        self.validate_settlement(value, "SUCCEEDED")
        b = value["source_selection"]
        return ["--source-selection", b["path"], "--source-selection-sha256", b["sha256"], "--source-selection-v3"]

    def zip_validation(self, queue, value):
        self._execution_authority()
        policy = self.live_binding(queue, value)
        from audit_asset_pack_freshness import source_contract_inventory
        from current_package_contract import validate_current_archive, scrub_package_brand_bytes
        inventory, missing = source_contract_inventory(self.project)
        need(not missing, "v8 source missing")
        archive = self.project / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
        forbidden = frozenset(row["sha256"] for side in ("portable_entries", "live_entries")
            for row in value["after"][side] if row["kind"] == "file" and self.runtime.protected_memory_path(row["path"]))
        runtime = policy.projected_files()["00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"]
        validate_current_archive(archive, forbidden_payload_hashes=forbidden, expected_runtime_manifest=scrub_package_brand_bytes(runtime))
        return policy.validate_zip(archive, policy.expected(inventory))
