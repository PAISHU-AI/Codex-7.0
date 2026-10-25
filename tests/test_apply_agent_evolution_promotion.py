from __future__ import annotations

import sys
from pathlib import Path

TEST_DIR = str(Path(__file__).resolve().parent)
if TEST_DIR not in sys.path:
    sys.path.insert(0, TEST_DIR)
from _agent_evolution_promotion_test_support import *

def test_legal_inspect_apply_verify_is_portable_only(governed: Fixture) -> None:
    protected_before = snapshots(governed.protected)
    inspected = promotion.inspect(governed.bundle_path, context=governed.context)
    assert inspected["ok"] and not inspected["mutation_performed"]
    result = promotion.apply(
        governed.bundle_path, governed.authorization_path, governed.receipt_path,
        context=governed.context,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"
    verified = promotion.verify(governed.receipt_path, context=governed.context)
    assert verified["ok"] and verified["arbitrary_argv_executed"] is False
    repeated = promotion.apply(
        governed.bundle_path, governed.authorization_path, governed.receipt_path,
        context=governed.context,
    )
    assert repeated["status"] == "ALREADY_APPLIED" and not repeated["mutation_performed"]
    assert snapshots(governed.protected) == protected_before
    for row in governed.bundle["target_bindings"]:
        assert promotion._target_matches(row, "post")
    receipt = json.loads(governed.receipt_path.read_text())
    assert stat.S_IMODE(governed.receipt_path.stat().st_mode) == 0o600
    assert stat.S_IMODE(Path(receipt["prepared_manifest_realpath"]).stat().st_mode) == 0o600
    for row in receipt["targets"]:
        assert stat.S_IMODE(Path(row["preimage_realpath"]).stat().st_mode) == 0o600


def test_prepare_derives_and_atomically_publishes_the_outer_bundle(governed: Fixture) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    protected_before = snapshots([*governed.targets, *governed.protected])
    result = promotion.prepare(
        governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
        context=governed.context,
    )
    assert result["ok"] and result["portable_mutation_performed"] is False
    assert result["approval_created"] is False and result["receipt_created"] is False
    assert stat.S_IMODE(output.stat().st_mode) == 0o600
    inspected = promotion.inspect(output, context=governed.context)
    assert inspected["ok"] and inspected["bundle_sha256"] == result["bundle_sha256"]
    assert snapshots([*governed.targets, *governed.protected]) == protected_before


def test_prepare_rejects_duplicate_output_without_replacing_it(governed: Fixture) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    promotion.prepare(
        governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
        context=governed.context,
    )
    before = output.read_bytes()
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert caught.value.code == "OUTPUT_EXISTS"
    assert output.read_bytes() == before


def test_prepare_rejects_inner_waiting_ledger_mismatch_without_output(governed: Fixture) -> None:
    ledger = json.loads(governed.artifacts["waiting_ledger"].read_text())
    ledger["promotion"]["bundle_sha256"] = "sha256:" + "0" * 64
    write_json(governed.artifacts["waiting_ledger"], ledger)
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()


@pytest.mark.parametrize("drift", ["target", "source"])
def test_prepare_target_or_source_drift_leaves_no_output(
    governed: Fixture, drift: str,
) -> None:
    path = governed.targets[0] if drift == "target" else governed.sources[0]
    path.write_bytes(b"drift before prepare\n")
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()


@pytest.mark.parametrize("tamper", ["executor", "old_schema", "extra_field"])
def test_prepare_rejects_executor_or_schema_contract_drift_without_output(
    governed: Fixture, tamper: str,
) -> None:
    waiting = json.loads(governed.artifacts["waiting"].read_text())
    if tamper == "executor":
        waiting["external_promoter"]["sha256"] = "sha256:" + "0" * 64
    elif tamper == "old_schema":
        waiting["schema_version"] = "paishu-rule-governor/evolution-promotion-bundle-v1"
    else:
        waiting["command"] = ["sh", "-c", "forbidden"]
    write_json(governed.artifacts["waiting"], waiting)
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()


def test_prepare_rejects_missing_and_symlink_inputs_without_output(governed: Fixture) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    missing = governed.transaction / "missing-ledger.json"
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], missing, output,
            context=governed.context,
        )
    real = governed.transaction / "ledger-copy.json"
    shutil.copyfile(governed.artifacts["waiting_ledger"], real)
    link = governed.transaction / "ledger-link.json"
    link.symlink_to(real)
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], link, output,
            context=governed.context,
        )
    assert not output.exists()


def test_prepare_postcheck_drift_removes_its_exact_output(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    original = promotion._write_bytes_new_atomic

    def write_then_drift(
        path: Path, payload: bytes, *, mode: int = 0o600,
    ) -> os.stat_result:
        created = original(path, payload, mode=mode)
        governed.sources[0].write_bytes(b"drift during publication\n")
        return created

    monkeypatch.setattr(promotion, "_write_bytes_new_atomic", write_then_drift)
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()


def test_prepare_atomic_publication_failure_leaves_no_output_or_temp(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    original = promotion.os.link

    def fail_final_link(source: Any, destination: Any, **kwargs: Any) -> None:
        if Path(destination) == output:
            raise OSError("injected publication failure")
        original(source, destination, **kwargs)

    monkeypatch.setattr(promotion.os, "link", fail_final_link)
    with pytest.raises(OSError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()
    assert not list(governed.transaction.glob(f".{output.name}.*"))


def test_prepare_output_name_is_absent_while_atomic_temp_is_written(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    original = promotion.os.write
    observed_write = False

    def observe_write(descriptor: int, payload: bytes) -> int:
        nonlocal observed_write
        observed_write = True
        assert not output.exists()
        return original(descriptor, payload)

    monkeypatch.setattr(promotion.os, "write", observe_write)
    promotion.prepare(
        governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
        context=governed.context,
    )
    assert observed_write and output.exists()


@pytest.mark.parametrize("tamper", ["replace", "mode", "hardlink"])
def test_prepare_rejects_postpublication_output_identity_drift_without_unlink(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch, tamper: str,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    sibling = governed.transaction / "third-party-hardlink.json"
    original = promotion._write_bytes_new_atomic
    published_payload = b""

    def publish_then_tamper(
        path: Path, payload: bytes, *, mode: int = 0o600,
    ) -> os.stat_result:
        nonlocal published_payload
        published_payload = payload
        created = original(path, payload, mode=mode)
        if tamper == "replace":
            path.unlink()
            path.write_bytes(payload)
            path.chmod(0o600)
            assert (path.stat().st_dev, path.stat().st_ino) != (
                created.st_dev, created.st_ino,
            )
        elif tamper == "mode":
            path.chmod(0o644)
        else:
            os.link(path, sibling)
        return created

    monkeypatch.setattr(promotion, "_write_bytes_new_atomic", publish_then_tamper)
    with pytest.raises(promotion.PromotionError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert output.exists() and output.read_bytes() == published_payload
    if tamper == "mode":
        assert stat.S_IMODE(output.stat().st_mode) == 0o644
    if tamper == "hardlink":
        assert sibling.exists() and output.stat().st_nlink == 2


def test_prepare_rejects_atomic_temp_replacement_without_unlinking_replacement(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    original = promotion.os.link
    replacement: Path | None = None
    replacement_payload = b""

    def replace_temp_then_link(source: Any, destination: Any, **kwargs: Any) -> None:
        nonlocal replacement, replacement_payload
        replacement = Path(source)
        replacement_payload = replacement.read_bytes()
        replacement.unlink()
        replacement.write_bytes(replacement_payload)
        replacement.chmod(0o600)
        original(source, destination, **kwargs)

    monkeypatch.setattr(promotion.os, "link", replace_temp_then_link)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert caught.value.code == "ATOMIC_LINK_IDENTITY_DRIFT"
    assert replacement is not None and replacement.exists()
    assert replacement.read_bytes() == replacement_payload
    assert output.exists() and output.read_bytes() == replacement_payload


@pytest.mark.parametrize("tamper", ["content", "mode", "hardlink"])
def test_prepare_exception_preserves_modified_atomic_temp(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch, tamper: str,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    captured: Path | None = None
    sibling = governed.transaction / "third-party-temp-hardlink.json"
    original = promotion.os.link

    def tamper_temp_then_fail(source: Any, destination: Any, **kwargs: Any) -> None:
        nonlocal captured
        captured = Path(source)
        if tamper == "content":
            captured.write_bytes(b"third-party modified temp\n")
        elif tamper == "mode":
            captured.chmod(0o644)
        else:
            original(captured, sibling)
        raise OSError("injected failure after temp tamper")

    monkeypatch.setattr(promotion.os, "link", tamper_temp_then_fail)
    with pytest.raises(OSError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert not output.exists()
    assert captured is not None and captured.exists()
    if tamper == "content":
        assert captured.read_bytes() == b"third-party modified temp\n"
    elif tamper == "mode":
        assert stat.S_IMODE(captured.stat().st_mode) == 0o644
    else:
        assert sibling.exists() and captured.stat().st_nlink == 2


def test_prepare_cleans_exact_bound_pair_when_temp_unlink_first_fails(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = governed.transaction / "RULE-GOVERNOR-BUNDLE.json"
    original = promotion.os.unlink
    injected = False
    captured: Path | None = None

    def fail_first_bound_temp_unlink(path: Any, *args: Any, **kwargs: Any) -> None:
        nonlocal injected, captured
        candidate = Path(path)
        if not injected and candidate.name.startswith(f".{output.name}."):
            injected = True
            captured = candidate
            raise OSError("injected first temp unlink failure")
        original(path, *args, **kwargs)

    monkeypatch.setattr(promotion.os, "unlink", fail_first_bound_temp_unlink)
    with pytest.raises(OSError):
        promotion.prepare(
            governed.artifacts["waiting"], governed.artifacts["waiting_ledger"], output,
            context=governed.context,
        )
    assert injected and captured is not None
    assert not output.exists() and not captured.exists()


@pytest.mark.parametrize("payload", [
    b'{"schema_version":"x","schema_version":"y"}',
    b'{"schema_version":NaN}',
])
def test_strict_json_rejects_duplicate_keys_and_nan(governed: Fixture, payload: bytes) -> None:
    before = snapshots(governed.targets)
    governed.bundle_path.write_bytes(payload)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.inspect(governed.bundle_path, context=governed.context)
    assert caught.value.code == "STRICT_JSON_REJECTED"
    assert snapshots(governed.targets) == before


def test_bundle_extra_field_is_rejected(governed: Fixture) -> None:
    governed.bundle["command"] = ["sh", "-c", "touch forbidden"]
    write_json(governed.bundle_path, governed.bundle)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.inspect(governed.bundle_path, context=governed.context)
    assert caught.value.code == "FIELD_SET_INVALID"


@pytest.mark.parametrize("tamper", ["waiting_schema", "ledger_bundle_digest", "readiness"])
def test_two_phase_waiting_chain_is_exact(governed: Fixture, tamper: str) -> None:
    if tamper == "waiting_schema":
        value = json.loads(governed.artifacts["waiting"].read_text())
        value["schema_version"] = promotion.BUNDLE_SCHEMA
        write_json(governed.artifacts["waiting"], value)
    elif tamper == "ledger_bundle_digest":
        value = json.loads(governed.artifacts["waiting_ledger"].read_text())
        value["promotion"]["bundle_sha256"] = "sha256:" + "0" * 64
        write_json(governed.artifacts["waiting_ledger"], value)
    else:
        waiting = json.loads(governed.artifacts["waiting"].read_text())
        source_path = Path(waiting["artifacts"]["source_ledger"]["realpath"])
        source = json.loads(source_path.read_text())
        source["evaluation"]["frozen_before_staging"] = False
        write_json(source_path, source)
        waiting["artifacts"]["source_ledger"]["sha256"] = sha_file(source_path)
        write_json(governed.artifacts["waiting"], waiting)
    reseal(governed)
    with pytest.raises(promotion.PromotionError):
        promotion.inspect(governed.bundle_path, context=governed.context)


@pytest.mark.parametrize("name", ["FROZEN-CASES.json", "frozen_evaluator.py"])
def test_frozen_validation_files_are_independently_rehashed(
    governed: Fixture, name: str,
) -> None:
    frozen = governed.transaction / "evaluation" / name
    frozen.write_bytes(frozen.read_bytes() + b"drift\n")
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.inspect(governed.bundle_path, context=governed.context)
    assert caught.value.code == "WAITING_VALIDATION_MISMATCH"


@pytest.mark.parametrize("drift", ["artifact", "authorization", "source", "target"])
def test_all_drift_fails_before_first_target_write(governed: Fixture, drift: str) -> None:
    if drift == "artifact":
        governed.artifacts["evaluation"].write_text("drift\n")
    elif drift == "authorization":
        value = json.loads(governed.authorization_path.read_text())
        value["live"] = True
        write_json(governed.authorization_path, value, 0o600)
    elif drift == "source":
        governed.sources[0].write_text("drift\n")
    else:
        governed.targets[0].write_text("drift\n")
    before = snapshots(governed.targets)
    with pytest.raises(promotion.PromotionError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert snapshots(governed.targets) == before
    assert not governed.receipt_path.exists()


def test_wrong_executor_hash_and_stale_current_prehash_are_zero_write(governed: Fixture) -> None:
    before = snapshots(governed.targets)
    governed.bundle["executor_sha256"] = "sha256:" + "0" * 64
    reseal(governed)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "EXECUTOR_HASH_MISMATCH"
    assert snapshots(governed.targets) == before

    governed.bundle["executor_sha256"] = sha_file(SCRIPT)
    current = governed.protected[1]
    row = governed.bundle["target_bindings"][0]
    row["pre_sha256"] = sha_file(current)
    row["pre_size"] = current.stat().st_size
    row["pre_mode"] = stat.S_IMODE(current.stat().st_mode)
    reseal(governed)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "TARGET_PREHASH_DRIFT"
    assert snapshots(governed.targets) == before


def test_artifact_race_during_preparation_fails_before_portable_write(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    before = snapshots(governed.targets)
    original = promotion._write_bytes_new
    injected = False

    def write_then_drift(path: Path, payload: bytes, *, mode: int = 0o600) -> None:
        nonlocal injected
        original(path, payload, mode=mode)
        if not injected and path.name.startswith(".paishu-promote-"):
            injected = True
            governed.artifacts["evaluation"].write_text("raced\n")

    monkeypatch.setattr(promotion, "_write_bytes_new", write_then_drift)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "ARTIFACT_DRIFT"
    assert snapshots(governed.targets) == before
    assert not governed.receipt_path.exists()
    assert not list(governed.portable.rglob(".paishu-promote-*.tmp"))


def test_old_staging_source_is_rejected(governed: Fixture) -> None:
    old = governed.transaction / "baseline-r1/paishu-ceo-agent/contracts/a.md"
    old.parent.mkdir(parents=True)
    shutil.copyfile(governed.sources[0], old)
    old.chmod(0o644)
    governed.bundle["target_bindings"][0]["candidate_source_realpath"] = str(old)
    reseal(governed)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.inspect(governed.bundle_path, context=governed.context)
    assert caught.value.code == "SOURCE_AUTHORITY_FORBIDDEN"


def test_integration_owner_cannot_use_candidate_staging(governed: Fixture) -> None:
    source = governed.transaction / "staging/paishu-ceo-agent/tests/test_a.py"
    source.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(governed.sources[1], source)
    source.chmod(0o644)
    governed.bundle["target_bindings"][1]["candidate_source_realpath"] = str(source)
    reseal(governed)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.inspect(governed.bundle_path, context=governed.context)
    assert caught.value.code == "SOURCE_ROOT_INVALID"


@pytest.mark.parametrize("mutation", ["duplicate", "missing", "out_of_order", "outside"])
def test_binding_set_and_order_are_fail_closed(governed: Fixture, mutation: str) -> None:
    rows = governed.bundle["target_bindings"]
    if mutation == "duplicate":
        rows.append(dict(rows[0]))
    elif mutation == "missing":
        rows.pop()
    elif mutation == "out_of_order":
        rows.reverse()
    else:
        outside = governed.project / "outside.md"
        outside.write_bytes(governed.targets[0].read_bytes())
        rows[0]["portable_realpath"] = str(outside)
    reseal(governed)
    with pytest.raises(promotion.PromotionError):
        promotion.inspect(governed.bundle_path, context=governed.context)


def test_symlink_leaf_ancestor_and_source_are_rejected(governed: Fixture) -> None:
    real = governed.project / "real-target.md"
    real.write_bytes(governed.targets[0].read_bytes())
    governed.targets[0].unlink()
    governed.targets[0].symlink_to(real)
    with pytest.raises(promotion.PromotionError):
        promotion.inspect(governed.bundle_path, context=governed.context)

    governed.targets[0].unlink()
    governed.targets[0].write_bytes(b"old contract\n")
    contracts = governed.portable / "contracts"
    external_dir = governed.project / "external-contracts"
    external_dir.mkdir()
    shutil.move(str(governed.targets[0]), external_dir / "a.md")
    contracts.rmdir()
    contracts.symlink_to(external_dir, target_is_directory=True)
    with pytest.raises(promotion.PromotionError):
        promotion.inspect(governed.bundle_path, context=governed.context)

    contracts.unlink()
    contracts.mkdir()
    (contracts / "a.md").write_bytes(b"old contract\n")
    source_real = governed.sources[0].with_name("real.md")
    governed.sources[0].rename(source_real)
    governed.sources[0].symlink_to(source_real)
    with pytest.raises(promotion.PromotionError):
        promotion.inspect(governed.bundle_path, context=governed.context)


def test_authorization_mode_and_scope_are_strict(governed: Fixture) -> None:
    governed.authorization_path.chmod(0o644)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "PRIVATE_MODE_INVALID"
    governed.authorization_path.chmod(0o600)
    value = json.loads(governed.authorization_path.read_text())
    value["platform_permission_granted_by_approval"] = True
    write_json(governed.authorization_path, value, 0o600)
    with pytest.raises(promotion.PromotionError) as caught:
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert caught.value.code == "AUTHORIZATION_BINDING_MISMATCH"


@pytest.mark.parametrize("replace_number", [1, 2])
def test_nth_target_replace_failure_compensates(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch, replace_number: int,
) -> None:
    original = promotion.os.replace
    target_names = {str(path) for path in governed.targets}
    counter = 0

    def injected(source: Any, destination: Any) -> None:
        nonlocal counter
        original(source, destination)
        if str(destination) in target_names:
            counter += 1
            if counter == replace_number:
                raise RuntimeError("injected replace failure")

    monkeypatch.setattr(promotion.os, "replace", injected)
    with pytest.raises(RuntimeError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    receipt = json.loads(governed.receipt_path.read_text())
    assert receipt["state"] == "COMPENSATED"
    assert_prestate(governed)


def test_receipt_and_fsync_failure_compensate(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_write = promotion._write_json_replace
    count = 0

    def receipt_failure(path: Path, value: Any) -> None:
        nonlocal count
        count += 1
        if count == 2:
            raise OSError("injected receipt fsync failure")
        original_write(path, value)

    monkeypatch.setattr(promotion, "_write_json_replace", receipt_failure)
    with pytest.raises(OSError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert json.loads(governed.receipt_path.read_text())["state"] == "COMPENSATED"
    assert_prestate(governed)


def test_directory_fsync_and_keyboard_interrupt_compensate(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_fsync = promotion._fsync_directory
    raised = False

    def fsync_failure(path: Path) -> None:
        nonlocal raised
        if not raised and path == governed.targets[0].parent and sha_file(governed.targets[0]) == governed.bundle["target_bindings"][0]["post_sha256"]:
            raised = True
            raise OSError("injected directory fsync failure")
        original_fsync(path)

    monkeypatch.setattr(promotion, "_fsync_directory", fsync_failure)
    with pytest.raises(OSError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert_prestate(governed)


def test_keyboard_interrupt_compensates(governed: Fixture, monkeypatch: pytest.MonkeyPatch) -> None:
    original = promotion.os.replace
    interrupted = False

    def injected(source: Any, destination: Any) -> None:
        nonlocal interrupted
        original(source, destination)
        if not interrupted and str(destination) == str(governed.targets[0]):
            interrupted = True
            raise KeyboardInterrupt

    monkeypatch.setattr(promotion.os, "replace", injected)
    with pytest.raises(KeyboardInterrupt):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    assert json.loads(governed.receipt_path.read_text())["state"] == "COMPENSATED"
    assert_prestate(governed)


def test_third_party_drift_is_not_overwritten_during_compensation(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = promotion.os.replace
    drifted = False

    def injected(source: Any, destination: Any) -> None:
        nonlocal drifted
        original(source, destination)
        if not drifted and str(destination) == str(governed.targets[0]):
            drifted = True
            governed.targets[0].write_bytes(b"third-party\n")
            raise RuntimeError("injected third-party drift")

    monkeypatch.setattr(promotion.os, "replace", injected)
    with pytest.raises(RuntimeError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    receipt = json.loads(governed.receipt_path.read_text())
    assert receipt["state"] == "COMPENSATION_BLOCKED"
    assert governed.targets[0].read_bytes() == b"third-party\n"
    assert promotion._target_matches(governed.bundle["target_bindings"][1], "pre")


def test_mode_only_third_party_drift_is_not_overwritten(
    governed: Fixture, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = promotion.os.replace
    drifted = False

    def injected(source: Any, destination: Any) -> None:
        nonlocal drifted
        original(source, destination)
        if not drifted and str(destination) == str(governed.targets[0]):
            drifted = True
            governed.targets[0].chmod(0o600)
            raise RuntimeError("injected mode-only drift")

    monkeypatch.setattr(promotion.os, "replace", injected)
    with pytest.raises(RuntimeError):
        promotion.apply(
            governed.bundle_path, governed.authorization_path, governed.receipt_path,
            context=governed.context,
        )
    receipt = json.loads(governed.receipt_path.read_text())
    assert receipt["state"] == "COMPENSATION_BLOCKED"
    assert sha_file(governed.targets[0]) == governed.bundle["target_bindings"][0]["post_sha256"]
    assert stat.S_IMODE(governed.targets[0].stat().st_mode) == 0o600


def test_prepared_and_applying_receipts_recover(governed: Fixture) -> None:
    prepared = prepare_only(governed)
    for row in prepared["targets"]:
        assert stat.S_IMODE(Path(row["temp_realpath"]).stat().st_mode) == 0o600
        assert stat.S_IMODE(Path(row["preimage_realpath"]).stat().st_mode) == 0o600
    assert stat.S_IMODE(governed.receipt_path.stat().st_mode) == 0o600
    result = promotion.recover(
        governed.receipt_path, governed.authorization_path, context=governed.context,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"


def test_applying_receipt_recovers_unrecorded_replaced_target(governed: Fixture) -> None:
    receipt = prepare_only(governed)
    first = receipt["targets"][0]
    os.replace(first["temp_realpath"], first["portable_realpath"])
    os.chmod(first["portable_realpath"], first["post_mode"])
    receipt["state"] = "APPLYING"
    promotion._write_json_replace(governed.receipt_path, receipt)
    result = promotion.recover(
        governed.receipt_path, governed.authorization_path, context=governed.context,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"
    for row in governed.bundle["target_bindings"]:
        assert promotion._target_matches(row, "post")


def test_recover_accepts_crash_window_temp_already_at_post_mode(governed: Fixture) -> None:
    receipt = prepare_only(governed)
    first = receipt["targets"][0]
    os.chmod(first["temp_realpath"], first["post_mode"])
    result = promotion.recover(
        governed.receipt_path, governed.authorization_path, context=governed.context,
    )
    assert result["state"] == "PORTABLE_VERIFIED_AWAITING_A4"
    assert all(promotion._target_matches(row, "post") for row in receipt["targets"])


@pytest.mark.parametrize("drift", ["authorization", "artifact"])
def test_partial_recovery_control_drift_fails_closed_without_writes(
    governed: Fixture, drift: str,
) -> None:
    receipt = prepare_only(governed)
    first = receipt["targets"][0]
    os.chmod(first["temp_realpath"], first["post_mode"])
    os.replace(first["temp_realpath"], first["portable_realpath"])
    receipt["state"] = "APPLYING"
    promotion._write_json_replace(governed.receipt_path, receipt)
    if drift == "authorization":
        value = json.loads(governed.authorization_path.read_text())
        value["approved"] = False
        write_json(governed.authorization_path, value, 0o600)
    else:
        governed.artifacts["evaluation"].write_bytes(b'{"drift":true}\n')
    before = snapshots(governed.targets)
    with pytest.raises(promotion.PromotionError):
        promotion.recover(
            governed.receipt_path, governed.authorization_path,
            context=governed.context,
        )
    assert snapshots(governed.targets) == before
    assert json.loads(governed.receipt_path.read_text())["state"] == "APPLYING"


