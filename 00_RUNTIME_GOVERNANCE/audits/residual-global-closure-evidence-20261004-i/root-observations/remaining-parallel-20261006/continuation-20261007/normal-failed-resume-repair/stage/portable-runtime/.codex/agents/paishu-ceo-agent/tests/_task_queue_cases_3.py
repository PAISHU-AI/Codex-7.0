from _task_queue_support import *

class QueueCaseTests3:
    def test_continuation_rejects_fd_swap_path_race_and_unmarked_reopen(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220011"
            approval = self.continuation_authorization(source, post_audit)
            alternate = self.root / "alternate-authorization.json"
            shutil.copyfile(approval, alternate)
            alternate.chmod(0o600)
            real_open = os.open
            swapped = False

            def swap_before_open(path: object, flags: int, *args: object) -> int:
                nonlocal swapped
                if not swapped and os.fspath(path) == os.fspath(approval):
                    swapped = True
                    os.replace(alternate, approval)
                return real_open(path, flags, *args)

            with mock.patch.object(QUEUE.os, "open", side_effect=swap_before_open):
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.read_private_json(approval)

            approval = self.continuation_authorization(source, post_audit)
            original_validator = QUEUE.validate_new_post_audit_directory
            calls = 0

            def create_between_checks(path: Path, **kwargs: object) -> Path:
                nonlocal calls
                calls += 1
                if calls == 2:
                    path.mkdir()
                return original_validator(path, **kwargs)

            frozen = self.queue_path.read_bytes()
            with mock.patch.object(
                QUEUE,
                "validate_new_post_audit_directory",
                side_effect=create_between_checks,
            ):
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.continue_to_remediate(
                        self.queue_path, post_audit, approval, source["revision"]
                    )
            self.assertEqual(self.queue_path.read_bytes(), frozen)
            post_audit.rmdir()

            continued = QUEUE.continue_to_remediate(
                self.queue_path, post_audit, approval, source["revision"]
            )
            unmarked = json.loads(json.dumps(continued))
            unmarked.pop("continuation")
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_queue_data(unmarked)
            repeated = json.loads(json.dumps(continued))
            repeated["revision"] += 1
            repeated["stage_history"].append({
                "stage": "REMEDIATE",
                "entered_at": QUEUE.now(),
                "revision": repeated["revision"],
            })
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_queue_data(repeated)

    def test_cli_validate_catalog_and_queue(self) -> None:
        queue = self.init()
        self.assertEqual(QUEUE.main(["validate-catalog", "--catalog", str(CATALOG)]), 0)
        self.assertEqual(QUEUE.main(["validate-queue", "--queue", str(self.queue_path)]), 0)
        self.assertEqual(queue["revision"], 0)

    def test_cli_validate_queue_reports_specific_ledger_error_code(self) -> None:
        queue = self.init()
        queue["catalog_sha256"] = "0" * 64
        dump(self.queue_path, queue)
        stderr = io.StringIO()
        with mock.patch("sys.stderr", stderr):
            self.assertEqual(
                QUEUE.main(["validate-queue", "--queue", str(self.queue_path)]),
                2,
            )
        receipt = json.loads(stderr.getvalue())
        self.assertEqual(receipt["schema_version"], QUEUE.ERROR_RECEIPT_SCHEMA)
        self.assertEqual(receipt["operation"], "validate-queue")
        self.assertEqual(receipt["error_class"], "validation")
        self.assertEqual(receipt["error_code"], "QUEUE_CATALOG_HASH_DRIFT")
        self.assertIsNone(receipt["last_failed_task"])

