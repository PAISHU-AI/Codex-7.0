# Additive V8: original V3-V7 implementations and literal pins are unchanged.
FRESH_MEMORY_SETTLEMENT_SCHEMA_V8 = "paishu-ceo-agent/fresh-memory-settlement-v8"

# Root provides this trusted context by explicit CLI or parent environment.
# None cannot authorize a settlement; its digest never comes from settlement.
V8_ROOT_PROFILE_CONTEXT = None


def _v8_profile(queue=None):
    import sys
    profile_module = Path(__file__).with_name("current_profile_v8.py")
    if profile_module.is_symlink() or not profile_module.is_file() or sha256_file(profile_module) != "48bbe8f4f37e734d00510f416599fe7e8d3b39d661acafb4a6659cb155c5d239":
        raise QueueError("V8 profile module hash drift")
    from current_profile_v8 import CurrentProfileV8
    binding = V8_ROOT_PROFILE_CONTEXT
    if binding is None:
        keys = ("PAISHU_CURRENT_PROFILE_PROJECT", "PAISHU_CURRENT_PROFILE_QUEUE_ID", "PAISHU_CURRENT_PROFILE_ENVELOPE", "PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256")
        if any(key in os.environ for key in keys):
            if not all(os.environ.get(key) for key in keys):
                raise QueueError("V8 trusted parent environment requires four explicit bindings")
            binding = {"project_root": os.environ[keys[0]], "queue_id": os.environ[keys[1]],
                "envelope_relative_path": os.environ[keys[2]], "envelope_sha256": os.environ[keys[3]]}
    if not isinstance(binding, dict) or set(binding) != {"project_root", "queue_id", "envelope_relative_path", "envelope_sha256"}:
        raise QueueError("V8 Root profile context not frozen")
    if queue is not None and (queue.get("queue_id") != binding["queue_id"] or queue.get("project_root") != binding["project_root"]):
        raise QueueError("V8 exact Queue context drift")
    from types import SimpleNamespace
    runtime = sys.modules.get(__name__) or SimpleNamespace(**globals())
    return CurrentProfileV8(runtime, Path(binding["project_root"]),
                            binding["envelope_relative_path"], binding["envelope_sha256"])


_before_v8_settlement = validate_fresh_memory_settlement
_before_v8_live = validate_current_profile_live_binding
_before_v8_zip = validate_current_profile_zip
_before_v8_arguments = selected_build_arguments
_before_v8_exit = selected_exit_fields
def validate_fresh_memory_settlement(value, outcome):
    if isinstance(value, dict) and value.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V8:
        return _v8_profile().validate_settlement(value, outcome)
    return _before_v8_settlement(value, outcome)


def validate_v8_profile_live_binding(queue, value):
    return _v8_profile(queue).live_binding(queue, value)


def validate_v8_current_prestate(queue, value, approved_prehashes):
    return _v8_profile(queue).prestate(queue, value, approved_prehashes)


def validate_current_profile_live_binding(queue, value):
    if value.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V8:
        return validate_v8_profile_live_binding(queue, value)
    return _before_v8_live(queue, value)


def validate_current_profile_zip(queue, value):
    if value.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V8:
        return _v8_profile(queue).zip_validation(queue, value)
    return _before_v8_zip(queue, value)


def selected_build_arguments(value):
    if value.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V8:
        return _v8_profile().build_arguments(value)
    return _before_v8_arguments(value)


def selected_exit_fields(queue, value):
    if value.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V8:
        policy = validate_v8_profile_live_binding(queue, value)
        return {"selected_source": policy.source_parity(), "source_selection_sha256": policy.digest}
    return _before_v8_exit(queue, value)


V8_SCOPE_MODULE_SHA256 = "ca10c2f7bdc11f8043970ffcb7f56c9d9cc450357dcec5eda527c45b317d731f"


def _v8_scope_module():
    import importlib.util
    profile_module = Path(__file__).with_name("current_profile_v8.py")
    if profile_module.is_symlink() or not profile_module.is_file() or sha256_file(profile_module) != "48bbe8f4f37e734d00510f416599fe7e8d3b39d661acafb4a6659cb155c5d239":
        raise QueueError("V8 profile module hash drift before scope import")
    module_path = Path(__file__).with_name("scope_engine_handover.py")
    # Filled from exact staged bytes by the candidate freezer.
    if module_path.is_symlink() or not module_path.is_file() or sha256_file(module_path) != V8_SCOPE_MODULE_SHA256:
        raise QueueError("V8 scope loader module hash drift")
    spec = importlib.util.spec_from_file_location("v8_scope_engine_handover", module_path)
    if spec is None or spec.loader is None:
        raise QueueError("V8 scope loader unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def v8_scope_marker_old_engine(queue, path, marker):
    import sys
    runtime = sys.modules[__name__]
    transitions = queue.get("engine_transitions", [])
    if (len(transitions) == 2
        and transitions[0].get("schema_version") == "paishu/root-source-profile-engine-handover-v1"
        and transitions[1].get("schema_version") == "paishu/root-late-current-v8-claim-correction-v1"):
        runtime, queue = _late_claim_module().first_marker_view(runtime, queue, path)
    return _v8_scope_module().marker_old_engine(runtime, queue, path, marker)


_before_v8_successor_link = validate_successor_link
_before_v8_continuation = validate_continuation_marker


def validate_continuation_marker(queue, catalog, summary, path=None, expected_engine_sha256=None):
    transitions = queue.get("engine_transitions", [])
    if transitions and transitions[0].get("schema_version") == "paishu/root-source-profile-engine-handover-v1":
        module = _v8_scope_module(); marker = transitions[0]
        old = v8_scope_marker_old_engine(queue, Path(marker["queue_path"]), marker)
        if expected_engine_sha256 not in (None, old):
            raise QueueError("V8 continuation engine override differs from Root proof")
        packet = {k: marker[k] for k in module.FIELDS}
        # This separately verified marker was appended after continuation. It
        # must not be replayed into the immutable completed-AUDIT source prefix.
        # Preserve every original field, task, event and predecessor byte value.
        legacy_view = copy.deepcopy(queue)
        legacy_view.pop("engine_transitions", None)
        return _before_v8_continuation(legacy_view, catalog, summary, path, old)
    return _before_v8_continuation(queue, catalog, summary, path, expected_engine_sha256)


def validate_successor_link(queue, *, expected_successor_engine_sha256=None):
    transitions = queue.get("engine_transitions", [])
    if transitions and transitions[0].get("schema_version") == "paishu/root-source-profile-engine-handover-v1":
        module = _v8_scope_module()
        marker = transitions[0]
        old = v8_scope_marker_old_engine(queue, Path(marker["queue_path"]), marker)
        if expected_successor_engine_sha256 not in (None, old):
            raise QueueError("V8 successor engine override differs from exact Root proof")
        # Reuse the original, unchanged matcher with the receipt-bound old
        # engine parameter; do not broaden any hash or lineage predicate.
        packet = {k: marker[k] for k in module.FIELDS}
        return _before_v8_successor_link(queue, expected_successor_engine_sha256=old)
    return _before_v8_successor_link(queue, expected_successor_engine_sha256=expected_successor_engine_sha256)


_before_v8_main = main


def main(argv=None):
    import sys
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments[0] == "source-profile-engine-handover":
        parser = argparse.ArgumentParser(prog="source-profile-engine-handover")
        parser.add_argument("--queue", required=True)
        parser.add_argument("--authorization", required=True)
        parser.add_argument("--authorization-sha256", required=True)
        parser.add_argument("--dry-run", action="store_true")
        args = parser.parse_args(arguments[1:])
        try:
            receipt = _v8_scope_module().handover(sys.modules[__name__], Path(args.queue),
                Path(args.authorization), args.authorization_sha256, dry_run=args.dry_run)
            output(receipt)
            return 0
        except (QueueError, ValueError, OSError) as exc:
            output({"ok": False, "error": str(exc), "queue_written": False})
            return 1
    # Generic V8 source context is independent trusted CLI input, never copied
    # from settlement. Future approved source counts reuse V8 without new code.
    flags = ("--root-profile-envelope", "--root-profile-envelope-sha256", "--root-profile-queue-id", "--root-profile-project")
    if any(flag in arguments for flag in flags):
        if not all(flag in arguments for flag in flags):
            raise QueueError("V8 Root profile CLI context requires all four explicit arguments")
        values = {}
        for flag in flags:
            if arguments.count(flag) != 1:
                raise QueueError("duplicate V8 Root profile CLI context")
            index = arguments.index(flag)
            if index + 1 == len(arguments):
                raise QueueError("missing V8 Root profile CLI context value")
            values[flag] = arguments[index + 1]
            del arguments[index:index + 2]
        global V8_ROOT_PROFILE_CONTEXT
        V8_ROOT_PROFILE_CONTEXT = {"project_root": values[flags[3]], "queue_id": values[flags[2]],
            "envelope_relative_path": values[flags[0]], "envelope_sha256": values[flags[1]]}
        _v8_profile().policy()
        os.environ.update(PAISHU_CURRENT_PROFILE_PROJECT=values[flags[3]],
            PAISHU_CURRENT_PROFILE_QUEUE_ID=values[flags[2]],
            PAISHU_CURRENT_PROFILE_ENVELOPE=values[flags[0]],
            PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256=values[flags[1]])
    return _before_v8_main(arguments)





# Root-owned exact VERIFY185 repair; no general predecessor allowance.
def _late_claim_module():
    import importlib.util
    source = Path(__file__).with_name("late_claim_correction.py")
    if source.is_symlink() or not source.is_file() or sha256_file(source) != "0aa586eb481b0407c27d020a0c531dde8c5960340c96f2853170d2eb610b676d":
        raise QueueError("late correction module hash drift")
    spec = importlib.util.spec_from_file_location("root_late_claim_correction", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def late_historic_approval_engine(queue, task_id, approval):
    import sys
    return _late_claim_module().historic_engine(sys.modules[__name__], queue, task_id, approval)


def late_claim_handover(path, authorization, authorization_sha256, dry_run=False):
    import sys
    return _late_claim_module().handover(sys.modules[__name__], path, authorization,
                                        authorization_sha256, dry_run=dry_run)


_before_late_stored_approval_engine = stored_remediation_approval_engine_sha256


def stored_remediation_approval_engine_sha256(queue):
    import sys
    transitions = queue.get("engine_transitions", [])
    if (len(transitions) == 2
        and transitions[0].get("schema_version") == "paishu/root-source-profile-engine-handover-v1"
        and transitions[1].get("schema_version") == "paishu/root-late-current-v8-claim-correction-v1"):
        module = _late_claim_module()
        _, receipt = module.proof(sys.modules[__name__], queue, Path(transitions[1]["queue_path"]))
        for task_id, record in queue["tasks"].items():
            approval = record.get("approval")
            if approval is None or record["definition"].get("action_class") not in {"A3", "A4"}:
                continue
            if task_id in receipt["historical_approval_hashes"]:
                module.historic_engine(sys.modules[__name__], queue, task_id, approval)
            elif approval.get("engine_sha256") != engine_sha256():
                raise QueueError("late fresh approval cannot inherit the old engine")
        # Historical rows are individually receipt-bound, not a global old
        # engine identity that a new task can inherit.
        return None
    return _before_late_stored_approval_engine(queue)


if __name__ == "__main__":
    raise SystemExit(main())
