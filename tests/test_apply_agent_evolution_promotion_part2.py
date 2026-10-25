from __future__ import annotations

import sys
from pathlib import Path

TEST_DIR = str(Path(__file__).resolve().parent)
if TEST_DIR not in sys.path:
    sys.path.insert(0, TEST_DIR)
from _agent_evolution_promotion_test_support import *
from _agent_evolution_promotion_test_support import _noop_row

def test_forged_self_hashed_active_receipt_has_no_recovery_authority(
    governed: Fixture,
) -> None:
    receipt = prepare_only(governed)
    arbitrary = governed.portable / "contracts/untargeted.md"
    arbitrary.write_bytes(b"independent canonical content\n")
    arbitrary.chmod(0o644)
    before = snapshots([*governed.targets, arbitrary])
    row = receipt["targets"][0]
    forged_preimage = Path(row["preimage_realpath"])
    forged_preimage.write_bytes(b"forged rollback payload\n")
    forged_preimage.chmod(0o600)
    row.update({
        "relative_target": "contracts/untargeted.md",
        "portable_realpath": str(arbitrary),
        "pre_sha256": sha_file(forged_preimage),
        "pre_size": forged_preimage.stat().st_size,
        "pre_mode": 0o644,
        "post_sha256": sha_file(arbitrary),
        "post_size": arbitrary.stat().st_size,
        "post_mode": 0o644,
    })
    receipt["state"] = "APPLYING"
    receipt["target_bindings_digest"] = sha_bytes(canonical([
        {field: item[field] for field in promotion.TARGET_FIELDS}
        for item in receipt["targets"]
    ]))
    manifest_path = Path(receipt["prepared_manifest_realpath"])
    manifest = json.loads(manifest_path.read_text())
    manifest["target_bindings_digest"] = receipt["target_bindings_digest"]
    manifest["targets"][0].update({
        "relative_target": row["relative_target"],
        "portable_realpath": row["portable_realpath"],
        "preimage_sha256": row["pre_sha256"],
    })
    write_json(manifest_path, manifest, 0o600)
    receipt["prepared_manifest_sha256"] = sha_file(manifest_path)
    promotion._write_json_replace(governed.receipt_path, receipt)
    authorization = json.loads(governed.authorization_path.read_text())
    authorization["approved"] = False
    write_json(governed.authorization_path, authorization, 0o600)
    with pytest.raises(promotion.PromotionError):
        promotion.recover(
            governed.receipt_path, governed.authorization_path,
            context=governed.context,
        )
    assert snapshots([*governed.targets, arbitrary]) == before


def test_recover_validates_all_controls_before_any_new_target_write(governed: Fixture) -> None:
    receipt = prepare_only(governed)
    first = receipt["targets"][0]
    second = receipt["targets"][1]
    os.chmod(first["temp_realpath"], first["post_mode"])
    os.replace(first["temp_realpath"], first["portable_realpath"])
    receipt["state"] = "APPLYING"
    promotion._write_json_replace(governed.receipt_path, receipt)
    Path(first["preimage_realpath"]).unlink()
    Path(second["temp_realpath"]).write_bytes(b"corrupt pending temp\n")
    second_before = governed.targets[1].read_bytes()
    with pytest.raises(promotion.PromotionError):
        promotion.recover(
            governed.receipt_path, governed.authorization_path,
            context=governed.context,
        )
    persisted = json.loads(governed.receipt_path.read_text())
    assert persisted["state"] == "COMPENSATION_BLOCKED"
    assert governed.targets[1].read_bytes() == second_before


def test_prepared_authorization_drift_cannot_reach_first_target_write(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    prepare_only(governed)
    original = promotion.load_authorization
    calls = 0

    def revoke_after_initial(path: Path, bundle: dict[str, Any]) -> tuple[dict[str, Any], bytes]:
        nonlocal calls
        result = original(path, bundle)
        calls += 1
        if calls == 1:
            value = json.loads(path.read_text())
            value["approved"] = False
            write_json(path, value, 0o600)
        return result

    monkeypatch.setattr(promotion, "load_authorization", revoke_after_initial)
    with pytest.raises(promotion.PromotionError):
        promotion.recover(
            governed.receipt_path, governed.authorization_path,
            context=governed.context,
        )
    assert_prestate(governed)
    assert json.loads(governed.receipt_path.read_text())["state"] == "COMPENSATED"


def test_terminal_success_has_a_fresh_final_authority_gate(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = promotion._write_json_replace
    revoked = False

    def revoke_after_last_target_receipt(path: Path, value: Any) -> None:
        nonlocal revoked
        original(path, value)
        if (
            not revoked
            and value.get("state") == "APPLYING"
            and value.get("completed_target_count") == len(value.get("targets", []))
        ):
            revoked = True
            authorization = json.loads(governed.authorization_path.read_text())
            authorization["approved"] = False
            write_json(governed.authorization_path, authorization, 0o600)

    monkeypatch.setattr(promotion, "_write_json_replace", revoke_after_last_target_receipt)
    with pytest.raises(promotion.PromotionError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert revoked
    assert_prestate(governed)
    assert json.loads(governed.receipt_path.read_text())["state"] == "COMPENSATED"


def test_orphaned_pre_receipt_controls_are_safely_recovered(governed: Fixture) -> None:
    work, _manifest = promotion._work_paths(governed.receipt_path, governed.bundle)
    work.mkdir(mode=0o700)
    (work / "preimage-0000.bin").write_bytes(governed.targets[0].read_bytes())
    (work / "preimage-0000.bin").chmod(0o600)
    suffix = governed.bundle["bundle_sha256"][7:23]
    orphan_temp = governed.targets[0].parent / f".paishu-promote-{suffix}-0000.tmp"
    orphan_temp.write_bytes(governed.sources[0].read_bytes())
    orphan_temp.chmod(0o600)
    result = promotion.apply(
        governed.bundle_path, governed.authorization_path, governed.receipt_path,
        context=governed.context,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"
    assert not orphan_temp.exists()


def test_unbound_orphan_controls_fail_closed_without_deletion(governed: Fixture) -> None:
    work, _manifest = promotion._work_paths(governed.receipt_path, governed.bundle)
    work.mkdir(mode=0o700)
    corrupt = work / "preimage-0000.bin"
    corrupt.write_bytes(b"unbound partial bytes")
    corrupt.chmod(0o600)
    suffix = governed.bundle["bundle_sha256"][7:23]
    orphan_temp = governed.targets[0].parent / f".paishu-promote-{suffix}-0000.tmp"
    orphan_temp.write_bytes(governed.sources[0].read_bytes())
    orphan_temp.chmod(0o600)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "ORPHAN_RECOVERY_BLOCKED"
    assert corrupt.exists() and orphan_temp.exists()
    assert not governed.receipt_path.exists()
    assert_prestate(governed)


def test_prepare_failure_never_unlinks_a_swapped_control(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = promotion._write_bytes_new
    swapped: Path | None = None

    def swap_then_fail(path: Path, payload: bytes, *, mode: int = 0o600) -> None:
        nonlocal swapped
        original(path, payload, mode=mode)
        if swapped is None and path.name.startswith(".paishu-promote-"):
            swapped = path
            path.write_bytes(b"third-party swapped control\n")
            path.chmod(0o600)
            raise RuntimeError("injected failure after control swap")

    monkeypatch.setattr(promotion, "_write_bytes_new", swap_then_fail)
    with pytest.raises(RuntimeError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert swapped is not None
    assert swapped.read_bytes() == b"third-party swapped control\n"
    assert not governed.receipt_path.exists()
    assert_prestate(governed)


def test_terminal_receipt_tamper_cannot_claim_compensation(governed: Fixture) -> None:
    promotion.apply(
        governed.bundle_path, governed.authorization_path, governed.receipt_path,
        context=governed.context,
    )
    receipt = json.loads(governed.receipt_path.read_text())
    receipt["state"] = "COMPENSATED"
    receipt["completed_target_count"] = 0
    receipt["failure"] = {"error_class": "tamper", "error_code": "FAKE"}
    for row in receipt["targets"]:
        row["phase"] = "COMPENSATED"
    promotion._write_json_replace(governed.receipt_path, receipt)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.recover(
            governed.receipt_path, governed.authorization_path,
            context=governed.context,
        )
    assert caught.value.code == "RECEIPT_TARGET_DRIFT"


def test_lock_replacement_is_detected_and_compensated(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = promotion._write_json_replace
    replaced = False

    def replace_lock_after_applying(path: Path, value: Any) -> None:
        nonlocal replaced
        original(path, value)
        if not replaced and value.get("state") == "APPLYING":
            replaced = True
            governed.context.lock_path.unlink()
            governed.context.lock_path.write_bytes(b"")
            governed.context.lock_path.chmod(0o600)

    monkeypatch.setattr(promotion, "_write_json_replace", replace_lock_after_applying)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "LOCK_IDENTITY_DRIFT"
    assert_prestate(governed)


def test_global_lock_rejects_concurrent_apply(governed: Fixture) -> None:
    lock = governed.context.lock_path
    descriptor = os.open(lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(promotion.PromotionError) as caught:
            promotion.apply(
                governed.bundle_path, governed.authorization_path, governed.receipt_path,
                context=governed.context,
            )
        assert caught.value.code == "PROMOTION_BUSY"
        assert not governed.receipt_path.exists()
        assert_prestate(governed)
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


def test_future_noop_apply_consumes_only_bound_temp(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    unrelated = tmp_path / ".paishu-promote-third-party.tmp"
    unrelated.write_bytes(b"third party\n")
    receipt_path = tmp_path / "receipt.json"
    receipt_path.write_bytes(b"{}\n")
    receipt_path.chmod(0o600)
    receipt = {
        "schema_version": promotion.RECEIPT_SCHEMA,
        "state": "PREPARED",
        "targets": [row],
        "completed_target_count": 0,
        "failure": None,
        "updated_at": "",
        "receipt_body_sha256": "",
    }
    result = promotion._apply_from_receipt(
        receipt_path,
        receipt,
        prewrite_check=lambda: None,
        assert_lock=lambda: None,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"
    assert not temp.exists()
    assert unrelated.read_bytes() == b"third party\n"


def test_noop_finalizer_is_idempotent_only_after_exact_poststate(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    assert promotion._consume_bound_noop_temp(row, allow_absent=False) is True
    assert promotion._consume_bound_noop_temp(row, allow_absent=True) is False


def test_noop_finalizer_rejects_symlink_without_touching_target(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    third_party = tmp_path / "third-party.bin"
    third_party.write_bytes(b"already promoted bytes\n")
    temp.unlink()
    temp.symlink_to(third_party)
    before = Path(row["portable_realpath"]).read_bytes()
    with pytest.raises(promotion.PromotionError):
        promotion._consume_bound_noop_temp(row, allow_absent=False)
    assert temp.is_symlink() and third_party.exists()
    assert Path(row["portable_realpath"]).read_bytes() == before


def test_noop_finalizer_rejects_hardlink_without_deleting_either_name(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    alias = tmp_path / "third-party-hardlink.bin"
    os.link(temp, alias)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion._consume_bound_noop_temp(row, allow_absent=False)
    assert caught.value.code == "NOOP_TEMP_IDENTITY_DRIFT"
    assert temp.exists() and alias.exists()


def test_noop_finalizer_rejects_target_or_source_drift(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    target = Path(row["portable_realpath"])
    target.write_bytes(b"third-party target drift\n")
    with pytest.raises(promotion.PromotionError):
        promotion._consume_bound_noop_temp(row, allow_absent=False)
    assert temp.exists()

    row, temp = _noop_row(tmp_path / "second")
    Path(row["candidate_source_realpath"]).write_bytes(b"source drift\n")
    with pytest.raises(promotion.PromotionError) as caught:
        promotion._consume_bound_noop_temp(row, allow_absent=False)
    assert caught.value.code == "SOURCE_DRIFT"
    assert temp.exists()


def test_noop_finalizer_rejects_unbound_or_incomplete_transaction(tmp_path: Path) -> None:
    row, temp = _noop_row(tmp_path)
    row["phase"] = "PREPARED"
    with pytest.raises(promotion.PromotionError) as caught:
        promotion._consume_bound_noop_temp(row, allow_absent=False)
    assert caught.value.code == "NOOP_FINALIZATION_BINDING_INVALID"
    assert temp.exists()


def test_terminal_verifier_contract_rejects_bound_noop_residue() -> None:
    source = SCRIPT.read_text(encoding="utf-8")
    assert "TERMINAL_NOOP_TEMP_REMAINS" in source
    assert "finalize-terminal-noop-temps" in source
    assert "FINALIZATION_AUTHORIZATION_SCHEMA" in source

